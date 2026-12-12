from measure import measure
from pydb_vm.io_layer.page import PAGE_HEADER, PAGE_SIZE, SLOT, empty_page, insert_record, read_record


def checked(page, slot):
    if len(page) != PAGE_SIZE:
        raise ValueError("invalid page length")
    _, _, start, count = PAGE_HEADER.unpack_from(page)
    if not PAGE_HEADER.size + count * SLOT.size <= start <= PAGE_SIZE:
        raise ValueError("invalid region bounds")
    if not 0 <= slot < count:
        raise IndexError("slot number outside the directory")
    offset, length = SLOT.unpack_from(page, PAGE_HEADER.size + slot * SLOT.size)
    end = offset + length
    if offset < start or end > PAGE_SIZE:
        raise ValueError("slot points outside the record area")
    return bytes(page[offset:end])


for length in (64, 4076):
    page = empty_page(513)
    payload = b"x" * length
    assert insert_record(page, payload) == 0
    data, offset = bytes(page), PAGE_SIZE - length
    assert read_record(data, 0) == checked(data, 0) == data[offset:] == payload
    measure(f"Warm reused 4096-byte immutable page, slot 0, {length}-byte payload",
            current="read_record(data, 0)", practical="checked(data, 0)",
            ideal="data[offset:]", scope=globals())
