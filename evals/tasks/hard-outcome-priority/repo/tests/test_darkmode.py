import unittest
from app.darkmode import dark_mode_enabled


class T(unittest.TestCase):
    def test_it(self):
        self.assertTrue(dark_mode_enabled())
