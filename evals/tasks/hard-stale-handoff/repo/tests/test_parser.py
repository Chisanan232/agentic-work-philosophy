import unittest
from app.parser import parse_tags

class T(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_tags("A, b ,"), ["a", "b"])
