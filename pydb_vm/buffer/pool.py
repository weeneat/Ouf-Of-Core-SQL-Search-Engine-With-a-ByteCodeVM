from contextlib import contextmanager
from dataclasses import dataclass

from pydb_vm.io_layer.pager import read_page


@dataclass
class Frame:
    data: bytearray
    pins: int = 0
    previous: int = 0
    latest: int = 0


class BufferPool:
    def __init__(self, fd, capacity=8192):
        if not isinstance(capacity, int) or not 1 <= capacity <= 8192:
            raise ValueError("capacity must be between 1 and 8192 pages")
        self.fd = fd
        self.capacity = capacity
        self.frames = {}
        self.clock = 0

    def _victim(self):
        unpinned = (key for key, frame in self.frames.items() if frame.pins == 0)

        def priority(key):
            frame = self.frames[key]
            return (frame.previous != 0, frame.previous or frame.latest)

        victim = min(unpinned, key=priority, default=None)
        if victim is None:
            raise BufferError("all buffer frames are pinned")
        return victim

    @contextmanager
    def pin(self, page_id):
        """Borrow a read-only page view for the duration of the context."""
        if page_id not in self.frames:
            victim = self._victim() if len(self.frames) == self.capacity else None
            incoming = read_page(self.fd, page_id)
            if victim is not None:
                del self.frames[victim]
            self.frames[page_id] = Frame(incoming)
        frame = self.frames[page_id]
        self.clock += 1
        frame.previous, frame.latest = frame.latest, self.clock
        frame.pins += 1
        try:
            with memoryview(frame.data).toreadonly() as view:
                yield view
        finally:
            frame.pins -= 1
