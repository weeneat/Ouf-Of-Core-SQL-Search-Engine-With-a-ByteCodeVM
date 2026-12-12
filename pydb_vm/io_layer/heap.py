"""An append-only heap of variable-length records in slotted pages."""
from .page import PAGE_HEADER, PAGE_SIZE, SLOT_SIZE, empty_page, insert_record, read_page_header
from .page import read_record
from .pager import allocate_page, page_count, read_page, write_page


def _load(fd, page_id):
    page = read_page(fd, page_id)
    header = read_page_header(page)
    if header.page_id != page_id:
        raise ValueError("heap page ID differs from its file position")
    return page, header


def append_record(fd: int, payload: bytes) -> tuple[int, int]:
    """Append under the writer lock and return the page ID and slot number."""
    required = len(payload) + SLOT_SIZE
    if required > PAGE_SIZE - PAGE_HEADER.size:
        raise ValueError("payload exceeds the single-page record limit")
    count = page_count(fd)
    if count:
        page, header = _load(fd, count - 1)
        if required <= header.record_start - PAGE_HEADER.size - header.slot_count * SLOT_SIZE:
            slot = insert_record(page, payload)
            write_page(fd, count - 1, page)
            return count - 1, slot
    page_id = allocate_page(fd)
    page = empty_page(page_id)
    slot = insert_record(page, payload)
    write_page(fd, page_id, page)
    return page_id, slot


def scan_records(fd: int):
    """Yield independent record bytes in physical page and slot order."""
    for page_id in range(page_count(fd)):
        page, header = _load(fd, page_id)
        for slot in range(header.slot_count):
            yield read_record(page, slot)
