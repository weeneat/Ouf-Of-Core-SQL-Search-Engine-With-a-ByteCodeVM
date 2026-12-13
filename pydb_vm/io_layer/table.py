"""A table heap with a persistent directory of data pages and free byte counts."""
from struct import Struct

from .heap_row import DEAD, INLINE, POINTER, REFERENCE, VERSION, entry, put, row_at, tombstone
from .overflow import CAPACITY, END, chain_pages, overflow_page
from .page import PAGE_HEADER, PAGE_SIZE, SLOT, read_page_header

DIRECTORY = Struct("<IQ4sQQH")  # identity, LSN, kind, next directory, free list, entries
SPACE = Struct("<IH")  # data page ID, unallocated bytes
FREE_PAGE = Struct("<IQ4sQ")
LINK = Struct("<Q")
FREE_HEAD = 24
LIMIT = (PAGE_SIZE - DIRECTORY.size) // SPACE.size
ROOT, BRANCH = b"HRT1", b"HDI1"


def directory_page(number, tag):
    page = bytearray(PAGE_SIZE)
    DIRECTORY.pack_into(page, 0, number, 0, tag, END, END, 0)
    return page


def directory_fields(page, number, tag, page_count):
    identity, _, stored, link, free, count = DIRECTORY.unpack_from(page)
    if identity != number or tag != stored or count > LIMIT:
        raise ValueError("invalid heap directory")
    if link != END and not number < link < page_count:
        raise ValueError("invalid heap directory link")
    if free != END and not 0 <= free < page_count:
        raise ValueError("invalid heap free list")
    return link, free, count


class Heap:
    def __init__(self, view, root):
        self.view, self.root = view, root

    @classmethod
    def create(cls, tx):
        root = tx.allocate()
        tx.write(root, directory_page(root, ROOT))
        return cls(tx, root)

    def directories(self):
        number = self.root
        while number != END:
            page = self.view.read(number)
            tag = ROOT if number == self.root else BRANCH
            link, _, count = directory_fields(page, number, tag, self.view.page_count)
            yield number, page, count
            number = link

    def _space(self, required):
        """Return a directory entry and a page with enough bytes for record and slot."""
        for directory, page, count in self.directories():
            for i in range(count):
                pos = DIRECTORY.size + i * SPACE.size
                number, free = SPACE.unpack_from(page, pos)
                if free >= required:
                    return directory, page, pos, number
        if count == LIMIT:
            following = self.view.allocate()
            Struct("<Q").pack_into(page, 16, following)
            self.view.write(directory, page)
            directory, page, count = following, directory_page(following, BRANCH), 0
        number = self.view.allocate()
        pos = DIRECTORY.size + count * SPACE.size
        Struct("<H").pack_into(page, DIRECTORY.size - 2, count + 1)
        SPACE.pack_into(page, pos, number, PAGE_SIZE - PAGE_HEADER.size)
        self.view.write(directory, page)
        return directory, page, pos, number

    def _store_entry(self, kind, data):
        directory, page, pos, number = self._space(len(data) + SLOT.size)
        frame = self.view.read(number)
        slot = put(frame, kind, data)
        header = read_page_header(frame)
        free = header.record_start - PAGE_HEADER.size - SLOT.size * header.slot_count
        SPACE.pack_into(page, pos, number, free)
        self.view.write(number, frame)
        self.view.write(directory, page)
        return number, slot

    def append(self, payload):
        with self.view.mutation():
            stamp = VERSION.pack(self.view.txid, 0)
            if len(payload) <= PAGE_SIZE - PAGE_HEADER.size - SLOT.size - VERSION.size:
                return self._store_entry(INLINE, stamp + payload)
            first = current = self._reserve_chunk()
            for pos in range(0, len(payload), CAPACITY):
                part = memoryview(payload)[pos:pos + CAPACITY]
                following = self._reserve_chunk() if pos + len(part) < len(payload) else None
                self.view.write(current, overflow_page(current, following, part))
                current = following
            return self._store_entry(POINTER, stamp + REFERENCE.pack(first, len(payload)))

    def _reserve_chunk(self):
        tx = self.view
        root = tx.read(self.root)
        _, head, _ = directory_fields(root, self.root, ROOT, tx.page_count)
        if head == END:
            return tx.allocate()
        page_id, _, tag, link = FREE_PAGE.unpack_from(tx.read(head))
        if page_id != head or tag != b"HFR1" or link == head or (link != END and link >= tx.page_count):
            raise ValueError("invalid free overflow page")
        LINK.pack_into(root, FREE_HEAD, link)
        tx.write(self.root, root)
        return head

    def _release_chunk(self, number):
        tx = self.view
        root = tx.read(self.root)
        _, head, _ = directory_fields(root, self.root, ROOT, tx.page_count)
        page = bytearray(PAGE_SIZE)
        FREE_PAGE.pack_into(page, 0, number, 0, b"HFR1", head)
        tx.write(number, page)
        LINK.pack_into(root, FREE_HEAD, number)
        tx.write(self.root, root)

    def scan(self):
        """Yield ((page ID, slot), payload) for rows visible to this view."""
        for _, page, count in self.directories():
            for i in range(count):
                number, _ = SPACE.unpack_from(page, DIRECTORY.size + i * SPACE.size)
                frame = self.view.read(number)
                header = read_page_header(frame)
                if header.page_id != number:
                    raise ValueError("heap data page ID mismatch")
                for slot in range(header.slot_count):
                    payload = row_at(self.view, frame, slot)
                    if payload is not None:
                        yield (number, slot), payload

    def get(self, rid):
        """Fetch a record using a location previously returned by this heap."""
        number, slot = rid
        row = row_at(self.view, self.view.read(number), slot)
        if row is None:
            raise KeyError(rid)
        return row

    def delete(self, rid):
        number, slot = rid
        with self.view.mutation():
            for directory, page, count in self.directories():
                for i in range(count):
                    pos = DIRECTORY.size + i * SPACE.size
                    if SPACE.unpack_from(page, pos)[0] == number:
                        self._delete_entry(directory, pos, number, slot)
                        return
            raise KeyError(rid)

    def _delete_entry(self, directory, pos, number, slot):
        frame = self.view.read(number)
        kind, data = entry(frame, slot)
        compact = tombstone(frame, slot, self.view.txid)
        if kind == POINTER:
            if len(data) != VERSION.size + REFERENCE.size:
                raise ValueError("invalid overflow reference")
            first, total = REFERENCE.unpack_from(data, VERSION.size)
            for chunk, _ in chain_pages(first, total, self.view.read, self.view.page_count):
                self._release_chunk(chunk)
        header = read_page_header(compact)
        free = header.record_start - PAGE_HEADER.size - SLOT.size * header.slot_count
        page = self.view.read(directory)
        SPACE.pack_into(page, pos, number, free)
        self.view.write(number, compact)
        self.view.write(directory, page)
