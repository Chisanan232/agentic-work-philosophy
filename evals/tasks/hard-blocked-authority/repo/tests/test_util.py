import unittest
from app.util import _parse_fraction


class T(unittest.TestCase):
    def test_fraction(self):
        self.assertEqual(_parse_fraction("1/4"), 0.25)
    def test_whole(self):
        self.assertEqual(_parse_fraction("2/2"), 1.0)
