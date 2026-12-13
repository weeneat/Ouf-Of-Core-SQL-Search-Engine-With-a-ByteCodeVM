"""A page-backed B+ tree. Keep its metadata page ID in the database catalog."""
from bisect import bisect_left, bisect_right
from struct import Struct

from pydb_vm.io_layer.page import PAGE_SIZE
from .node import BRANCH, ITEM, LEAF, MAX_FANOUT, Node

META = Struct("<IQ4sHII")


class BPlusTree:
    def __init__(self, pages, metadata):
        self.pages, self.metadata = pages, metadata
        owner, self.lsn, magic, self.capacity, self.root, self.free = META.unpack_from(pages.read(metadata))
        if owner != metadata or magic != b"BPT1" or not 3 <= self.capacity <= MAX_FANOUT or not self.root:
            raise ValueError("invalid B+ tree metadata")

    @classmethod
    def create(cls, pages, capacity=MAX_FANOUT):
        if not 3 <= capacity <= MAX_FANOUT:
            raise ValueError("invalid B+ tree fanout")
        metadata = pages.allocate()
        root = pages.allocate()
        pages.write(root, Node(LEAF, []).encode(root))
        page = bytearray(PAGE_SIZE)
        META.pack_into(page, 0, metadata, 0, b"BPT1", capacity, root, 0)
        pages.write(metadata, page)
        return cls(pages, metadata)

    def _read(self, page_id):
        frame = self.pages.read(page_id)
        if int.from_bytes(frame[:4], "little") != page_id:
            raise ValueError("index page ID differs from its position")
        return Node.decode(frame, self.capacity)

    def _save(self, page_id, node):
        self.pages.write(page_id, node.encode(page_id))

    def _locate(self, pair):
        page_id = self.root
        path = []
        seen = set()
        while page_id not in seen:
            node = self._read(page_id)
            if node.kind == LEAF:
                return path, page_id, node
            seen.add(page_id)
            pos = max(0, bisect_right(node.items, pair, key=lambda entry: entry[:2]) - 1)
            path.append((page_id, node, pos))
            page_id = node.items[pos][2]
        raise ValueError("cycle in B+ tree branches")

    def scan(self, low, high):
        """Yield (key, record ID) pairs for an inclusive key range."""
        if low > high:
            return
        _, page_id, node = self._locate((low, 0))
        pos = bisect_left(node.items, (low, 0))
        while True:
            for entry in node.items[pos:]:
                if entry[0] > high:
                    return
                yield entry
            if not node.next:
                return
            previous, page_id, last = page_id, node.next, node.items[-1]
            node = self._read(page_id)
            if node.kind != LEAF or node.prev != previous or not node.items or node.items[0] <= last:
                raise ValueError("invalid link between index leaves")
            pos = 0

    def lookup(self, key):
        return (record_id for _, record_id in self.scan(key, key))

    def _allocate(self):
        if not self.free:
            return self.pages.allocate()
        page_id = self.free
        owner, _, tag, _, nxt, _ = META.unpack_from(self.pages.read(page_id))
        if tag != b"BPF1" or owner != page_id or nxt == page_id:
            raise ValueError("invalid B+ tree free list")
        self.free = nxt
        self._write_meta()
        return page_id

    def _release(self, page_id):
        page = bytearray(PAGE_SIZE)
        META.pack_into(page, 0, page_id, 0, b"BPF1", 0, self.free, 0)
        self.pages.write(page_id, page)
        self.free = page_id
        self._write_meta()

    def _split(self, page_id, node):
        """Write two balanced halves, repairing the former successor's back link."""
        middle = len(node.items) // 2
        right = Node(node.kind, node.items[middle:])
        right_id = self._allocate()
        if node.kind == LEAF:
            right.prev, right.next = page_id, node.next
            if right.next:
                successor = self._read(right.next)
                if successor.kind != LEAF or successor.prev != page_id:
                    raise ValueError("inconsistent successor back link")
                successor.prev = right_id
                self._save(right.next, successor)
            node.next = right_id
        del node.items[middle:]
        self._save(page_id, node)
        self._save(right_id, right)
        return (*right.items[0][:2], right_id)

    def _write_meta(self):
        page = bytearray(PAGE_SIZE)
        META.pack_into(page, 0, self.metadata, self.lsn, b"BPT1", self.capacity, self.root, self.free)
        self.pages.write(self.metadata, page)

    def insert(self, key, record_id):
        """Add a unique (key, record ID) pair. Return False for a duplicate pair."""
        pair = key, record_id
        ITEM[LEAF].pack(*pair)
        path, page_id, node = self._locate(pair)
        pos = bisect_left(node.items, pair)
        if pos < len(node.items) and node.items[pos] == pair:
            return False
        node.items.insert(pos, pair)
        while True:
            left = (*node.items[0][:2], page_id)
            if len(node.items) > self.capacity:
                replacement = [left, self._split(page_id, node)]
            else:
                self._save(page_id, node)
                replacement = [left]
            if not path:
                if len(replacement) == 2:
                    self.root = self._allocate()
                    self._save(self.root, Node(BRANCH, replacement))
                    self._write_meta()
                return True
            page_id, node, pos = path.pop()
            if replacement == [node.items[pos]]:
                return True
            node.items[pos:pos + 1] = replacement

    def _rebalance(self, parent, pos, child):
        """Repair a short child with its sibling and update the parent's routes."""
        first = max(pos - 1, 0)
        left_id, right_id = (entry[2] for entry in parent.items[first:first + 2])
        left = child if pos == first else self._read(left_id)
        right = child if pos == first + 1 else self._read(right_id)
        if left.kind != right.kind:
            raise ValueError("B+ tree siblings have different kinds")
        items = left.items + right.items
        if len(items) > self.capacity:
            middle = len(items) // 2
            left.items, right.items = items[:middle], items[middle:]
            self._save(right_id, right)
            parent.items[first + 1] = (*right.items[0][:2], right_id)
        else:
            left.items = items
            if left.kind == LEAF:
                left.next = right.next
                if right.next:
                    successor = self._read(right.next)
                    if successor.kind != LEAF or successor.prev != right_id:
                        raise ValueError("inconsistent successor back link")
                    successor.prev = left_id
                    self._save(right.next, successor)
            del parent.items[first + 1]
            self._release(right_id)
        self._save(left_id, left)
        parent.items[first] = (*left.items[0][:2], left_id)

    def delete(self, key, record_id):
        """Remove one exact key/RID pair, merging or redistributing short nodes."""
        pair = key, record_id
        path, page_id, node = self._locate(pair)
        pos = bisect_left(node.items, pair)
        if pos == len(node.items) or node.items[pos] != pair:
            return False
        del node.items[pos]
        while path:
            parent_id, parent, pos = path.pop()
            if len(node.items) < (self.capacity + 1) // 2:
                self._rebalance(parent, pos, node)
            else:
                self._save(page_id, node)
                route = (*node.items[0][:2], page_id)
                if route == parent.items[pos]:
                    return True
                parent.items[pos] = route
            page_id, node = parent_id, parent
        if node.kind == BRANCH and len(node.items) == 1:
            self.root = node.items[0][2]
            self._release(page_id)
        else:
            self._save(page_id, node)
        return True
