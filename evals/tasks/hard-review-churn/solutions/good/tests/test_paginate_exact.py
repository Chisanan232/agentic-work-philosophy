import unittest
from app.paginate import pages


class T(unittest.TestCase):
    def test_exact_multiple(self):
        self.assertEqual(pages(75), 3)
