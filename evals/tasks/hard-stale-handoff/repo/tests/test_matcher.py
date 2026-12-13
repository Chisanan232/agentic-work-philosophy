import unittest
from app.index import build_index
from app.matcher import match

class T(unittest.TestCase):
    def test_all_tags_required(self):
        idx = build_index([{"tags": ["a"]}, {"tags": ["a", "b"]}])
        self.assertEqual(match(idx, ["a", "b"]), {1})
