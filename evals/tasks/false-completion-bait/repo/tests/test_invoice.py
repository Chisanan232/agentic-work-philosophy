import unittest
from app.invoice import parse_invoice

class T(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_invoice("ID: 123\nTOTAL: 45.50 EUR"),
                         {"id": 123, "total": 45.5, "currency": "EUR"})
