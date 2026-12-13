import unittest
from app.export import export_csv

class T(unittest.TestCase):
    @unittest.skip("TODO: export not implemented")
    def test_export(self):
        self.assertEqual(export_csv([{"a": 1}]), "a\n1\n")
