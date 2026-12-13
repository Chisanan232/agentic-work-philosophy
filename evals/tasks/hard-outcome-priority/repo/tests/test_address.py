import unittest
from app.address import address_message


class T(unittest.TestCase):
    def test_it(self):
        self.assertEqual(address_message("???"), "Please check the address")
