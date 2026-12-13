from contextlib import contextmanager
from dataclasses import dataclass

from pydb_vm.io_layer.pager import read_page


@dataclass
class Frame:
    data: bytearray
    pins: int = 0


class BufferPool:
    def __init__(self, fd, capacity=8192):
        if not isinstance(capacity, int) or not 1 <= capacity <= 8192:
            raise ValueError("capacity must be between 1 and 8192 pages")
        self.fd = fd
        self.capacity = capacity
        self.frames = {}

    @contextmanager
    def pin(self, page_id):
        """Borrow a read-only page view for the duration of the context."""
        if page_id not in self.frames:
            if len(self.frames) == self.capacity:
                raise BufferError("no free buffer frame")
            self.frames[page_id] = Frame(read_page(self.fd, page_id))
        frame = self.frames[page_id]
        frame.pins += 1
        try:
            with memoryview(frame.data).toreadonly() as view:
                yield view
        finally:
            frame.pins -= 1
