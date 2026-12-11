import unittest
from app.model import make_order

class T(unittest.TestCase):
    def test_make(self):
        self.assertEqual(make_order(1, 2.5), {"id": 1, "total": 2.5})
