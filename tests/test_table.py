import unittest

from pydb_vm.io_layer.table import DIRECTORY, END, ROOT, directory_fields, directory_page


class DirectoryTests(unittest.TestCase):
    def test_directory_fields_and_invalid_links(self):
        page = directory_page(1, ROOT)
        self.assertEqual(directory_fields(page, 1, ROOT, 3), (END, END, 0))
        DIRECTORY.pack_into(page, 0, 1, 0, ROOT, 1, END, 0)
        with self.assertRaises(ValueError):
            directory_fields(page, 1, ROOT, 3)
