import unittest
from app.cli import cli_filter

class T(unittest.TestCase):
    def test_filter(self):
        items = [{"name": "x", "tags": ["a"]}, {"name": "y", "tags": ["a", "b"]}]
        self.assertEqual(cli_filter("a,b", items), ["y"])
