import unittest

from functools import partial
from tempfile import TemporaryFile
from types import SimpleNamespace
from pydb_vm.io_layer.pager import allocate_page, read_page, write_page
from pydb_vm.index.btree import BPlusTree, META
from pydb_vm.index.node import BRANCH, LEAF, MAX_FANOUT, Node


class NodeTests(unittest.TestCase):
    def test_binary_nodes(self):
        for node in (Node(LEAF, [(-5, 0), (7, 11)], 2, 9), Node(BRANCH, [(4, 6, 8)])):
            self.assertEqual(Node.decode(node.encode(), MAX_FANOUT), node)
        with self.assertRaises(ValueError):
            Node.decode(Node(LEAF, [(2, 1), (1, 1)]).encode(), 4)

    def test_open_metadata_and_reject_damaged_root(self):
        meta = META.pack(0, 0, b"BPT1", 3, 1, 0) + bytes(4096 - META.size)
        pages = [meta, Node(LEAF, []).encode(1)]
        tree = BPlusTree(SimpleNamespace(read=pages.__getitem__), 0)
        self.assertEqual(tree._read(tree.root), Node(LEAF, []))
        pages[1] = Node(LEAF, []).encode(3)
        with self.assertRaises(ValueError):
            tree._read(1)


class TreeTests(unittest.TestCase):
    def setUp(self):
        file = TemporaryFile()
        self.addCleanup(file.close)
        fd = file.fileno()
        self.pages = SimpleNamespace(allocate=partial(allocate_page, fd),
                                     read=partial(read_page, fd), write=partial(write_page, fd))
        self.tree = BPlusTree.create(self.pages, 3)

    def test_reopen_by_metadata_id(self):
        tree = BPlusTree(self.pages, self.tree.metadata)
        self.assertEqual((tree.capacity, tree._read(tree.root)), (3, Node(LEAF, [])))

    def test_range_and_duplicate_lookup_cross_leaves(self):
        t = self.tree
        left, right = self.pages.allocate(), self.pages.allocate()
        t._save(left, Node(LEAF, [(2, 1), (5, 2)], next=right))
        t._save(right, Node(LEAF, [(5, 8), (9, 3)], prev=left))
        t._save(t.root, Node(BRANCH, [(2, 1, left), (5, 8, right)]))
        self.assertEqual(list(t.scan(3, 8)), [(5, 2), (5, 8)])
        self.assertEqual(list(t.lookup(5)), [2, 8])
        self.assertEqual(list(t.lookup(1)), [])

    def test_split_repairs_leaf_neighbors(self):
        t = self.tree
        successor = t._allocate()
        t._save(successor, Node(LEAF, [(8, 0)], prev=t.root))
        too_many = Node(LEAF, [(i, 0) for i in range(4)], next=successor)
        key, rid, middle = t._split(t.root, too_many)
        self.assertEqual((key, rid), (2, 0))
        self.assertEqual(t._read(t.root), Node(LEAF, [(0, 0), (1, 0)], next=middle))
        self.assertEqual(t._read(middle), Node(LEAF, [(2, 0), (3, 0)], t.root, successor))
        self.assertEqual(t._read(successor).prev, middle)

    def test_insert_across_levels_and_reopen(self):
        t = self.tree
        pairs = [(i % 5, i) for i in reversed(range(50))]
        for pair in pairs:
            self.assertTrue(t.insert(*pair))
        self.assertFalse(t.insert(*pairs[-1]))
        reopened = BPlusTree(self.pages, t.metadata)
        self.assertEqual(list(reopened.scan(0, 4)), sorted(pairs))
        self.assertEqual(list(reopened.lookup(3)), sorted(r for k, r in pairs if k == 3))

    def test_reuse_unlinked_nodes_after_reopen(self):
        t = self.tree
        first, second = t._allocate(), t._allocate()
        t._release(first)
        t._release(second)
        opened = BPlusTree(self.pages, t.metadata)
        self.assertEqual([opened._allocate(), opened._allocate()], [second, first])
        self.assertEqual(opened.free, 0)

    def test_merge_and_redistribute_leaf_siblings(self):
        t = self.tree
        for n in (2, 3):
            left, right = t._allocate(), t._allocate()
            t._save(right, Node(LEAF, [(i, 0) for i in range(2, n + 2)], prev=left))
            parent = Node(BRANCH, [(0, 0, left), (2, 0, right)])
            t._rebalance(parent, 0, Node(LEAF, [(0, 0)], next=right))
            if n == 2:
                self.assertEqual(parent.items, [(0, 0, left)])
                self.assertEqual(t._read(left).next, 0)
            else:
                self.assertEqual(parent.items, [(0, 0, left), (3, 0, right)])
                self.assertEqual(t._read(right).items, [(3, 0), (4, 0)])

    def test_delete_rebalances_all_levels_and_collapses_root(self):
        t = self.tree
        remaining = {(i % 7 - 3, i) for i in range(79)}
        for pair in sorted(remaining):
            t.insert(*pair)
        for pair in sorted(remaining, key=lambda p: (p[1] % 5, p[0], -p[1])):
            self.assertTrue(t.delete(*pair))
            self.assertFalse(t.delete(*pair))
            remaining.remove(pair)
            self.assertEqual(list(t.scan(-3, 3)), sorted(remaining))
        opened = BPlusTree(self.pages, t.metadata)
        self.assertEqual(opened._read(opened.root), Node(LEAF, []))
        self.assertTrue(opened.insert(-1, 9))

    def test_randomized_ranges_against_reference(self):
        from random import Random
        rng = Random(513)
        for fanout in (3, 4, 5):
            t = BPlusTree.create(self.pages, fanout)
            expected = set()
            for _ in range(300):
                pair = rng.randrange(-7, 8), rng.randrange(13)
                if rng.getrandbits(1):
                    self.assertEqual(t.insert(*pair), pair not in expected)
                    expected.add(pair)
                else:
                    self.assertEqual(t.delete(*pair), pair in expected)
                    expected.discard(pair)
                low, high = sorted(rng.sample(range(-8, 9), 2))
                self.assertEqual(list(t.scan(low, high)), sorted(p for p in expected if low <= p[0] <= high))
                self.assertEqual(list(t.lookup(low)), sorted(r for k, r in expected if k == low))
            self.check_structure(t, expected)

    def check_structure(self, t, expected):
        leaves, depths, seen = [], set(), set()
        def visit(page_id, depth):
            self.assertNotIn(page_id, seen)
            seen.add(page_id)
            node = t._read(page_id)
            if page_id != t.root:
                self.assertGreaterEqual(len(node.items), (t.capacity + 1) // 2)
            if node.kind == LEAF:
                leaves.append((page_id, node))
                depths.add(depth)
            else:
                for key, rid, child_id in node.items:
                    self.assertEqual(visit(child_id, depth + 1), (key, rid))
            return node.items[0][:2] if node.items else None
        visit(t.root, 0)
        self.assertEqual(len(depths), 1)
        ids = [0] + [page_id for page_id, _ in leaves] + [0]
        for i, (_, leaf) in enumerate(leaves, 1):
            self.assertEqual((leaf.prev, leaf.next), (ids[i - 1], ids[i + 1]))
        self.assertEqual([pair for _, leaf in leaves for pair in leaf.items], sorted(expected))
