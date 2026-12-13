from collections import OrderedDict
from contextlib import contextmanager
from dataclasses import dataclass

from pydb_vm.io_layer.pager import read_page, write_page


@dataclass
class Frame:
    data: bytearray
    dirty: bool = False
    pins: int = 0
    previous: int = 0
    latest: int = 0


class BufferPool:
    def __init__(self, fd, capacity=8192, *, before_write=None):
        """before_write(page_id, image) must make the page WAL durable or raise."""
        if not isinstance(capacity, int) or not 1 <= capacity <= 8192:
            raise ValueError("capacity must be between 1 and 8192 pages")
        self.before_write = before_write
        self.fd = fd
        self.capacity = capacity
        self.frames = {}
        self.clock = 0
        self.hits = 0
        self.misses = 0
        self.evictions = 0
        self.peak_frames = 0
        self.cold = OrderedDict()  # One-touch frames, oldest arrival first.

    def _victim(self):
        for key in self.cold:
            if not self.frames[key].pins:
                return key
        unpinned = (key for key, frame in self.frames.items() if frame.pins == 0)

        def priority(key):
            frame = self.frames[key]
            return (frame.previous != 0, frame.previous or frame.latest)

        victim = min(unpinned, key=priority, default=None)
        if victim is None:
            raise BufferError("all buffer frames are pinned")
        return victim

    def _flush(self, page_id):
        frame = self.frames[page_id]
        if frame.dirty:
            if frame.pins:
                raise BufferError("cannot flush a pinned dirty page")
            if self.before_write is not None:
                with memoryview(frame.data).toreadonly() as image:
                    self.before_write(page_id, image)
            write_page(self.fd, page_id, frame.data)
            frame.dirty = False

    def flush(self):
        """Write dirty unpinned frames to the file; durability requires fsync."""
        for page_id in self.frames:
            self._flush(page_id)

    @contextmanager
    def pin(self, page_id, *, write=False, load=None):
        """Borrow a scoped page view. Request write access to mark the frame dirty."""
        if load is not None and write:
            raise ValueError("custom page sources are read-only")
        if page_id not in self.frames:
            victim = self._victim() if len(self.frames) == self.capacity else None
            incoming = read_page(self.fd, page_id) if load is None else load(page_id)
            if victim is not None:
                self._flush(victim)
                self.cold.pop(victim, None)
                del self.frames[victim]
                self.evictions += 1
            self.frames[page_id] = Frame(incoming)
            self.cold[page_id] = None
            self.misses += 1
            self.peak_frames = max(self.peak_frames, len(self.frames))
        else:
            self.hits += 1
            self.cold.pop(page_id, None)
        frame = self.frames[page_id]
        self.clock += 1
        frame.previous, frame.latest = frame.latest, self.clock
        frame.pins += 1
        try:
            if write:
                frame.dirty = True
            view = memoryview(frame.data)
            with (view if write else view.toreadonly()) as borrowed:
                yield borrowed
        finally:
            frame.pins -= 1
