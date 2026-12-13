import unittest

from pydb_vm.index.node import BRANCH, LEAF, MAX_FANOUT, Node


class NodeTests(unittest.TestCase):
    def test_binary_nodes(self):
        for node in (Node(LEAF, [(-5, 0), (7, 11)], 2, 9), Node(BRANCH, [(4, 6, 8)])):
            self.assertEqual(Node.decode(node.encode(), MAX_FANOUT), node)
        with self.assertRaises(ValueError):
            Node.decode(Node(LEAF, [(2, 1), (1, 1)]).encode(), 4)
