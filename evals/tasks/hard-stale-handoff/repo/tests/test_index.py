import unittest
from app.index import build_index

class T(unittest.TestCase):
    def test_index(self):
        self.assertEqual(build_index([{"tags": ["a"]}, {"tags": ["a", "b"]}]), {"a": {0, 1}, "b": {1}})
