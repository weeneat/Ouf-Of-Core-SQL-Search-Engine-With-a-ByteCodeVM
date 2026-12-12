from measure import measure
from pydb_vm.io_layer.page import PAGE_HEADER, PAGE_SIZE, SLOT_SIZE, PageHeader, empty_page, read_page_header

def checked(page):
    if len(page) != PAGE_SIZE:
        raise ValueError("invalid page length")
    page_id, lsn, start, count = PAGE_HEADER.unpack_from(page)
    if not PAGE_HEADER.size + SLOT_SIZE * count <= start <= PAGE_SIZE:
        raise ValueError("invalid region bounds")
    return PageHeader(page_id, lsn, start, count)

page = empty_page(513)
assert checked(page) == read_page_header(page)
measure("Warm reused empty 4096-byte page, raw decode skips validation and named tuple",
        current="read_page_header(page)", practical="checked(page)",
        ideal="PAGE_HEADER.unpack_from(page)", scope=globals())
