import unittest
from app.theme import button_colour


class T(unittest.TestCase):
    def test_it(self):
        self.assertEqual(button_colour(), "green")
