import math
import unittest

from pydb_vm.index.bm25 import bm25, inverse_frequency, tokens


class TextTests(unittest.TestCase):
    def test_unicode_and_repeated_terms(self):
        self.assertEqual(list(tokens("STRASSE/Straße β_2\n")), ["strasse", "strasse", "β", "2"])
        self.assertEqual(list(tokens("...")), [])

    def test_hand_computed_weight(self):
        idf = inverse_frequency(3, 2)
        self.assertAlmostEqual(idf, math.log(1.6))
        self.assertAlmostEqual(bm25(2, 2, 2, idf), math.log(1.6) * 4.4 / 3.2)
