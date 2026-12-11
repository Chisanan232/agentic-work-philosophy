import unittest
from app.pricing import final_price

class T(unittest.TestCase):
    def test_discount(self):
        self.assertEqual(final_price(200, 10), 180.0)
    def test_no_discount(self):
        self.assertEqual(final_price(50, 0), 50.0)
