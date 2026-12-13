"""A table heap with a persistent directory of data pages and free byte counts."""
from struct import Struct

from .overflow import END
from .page import PAGE_SIZE

DIRECTORY = Struct("<IQ4sQQH")  # identity, LSN, kind, next directory, free list, entries
SPACE = Struct("<IH")  # data page ID, unallocated bytes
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
