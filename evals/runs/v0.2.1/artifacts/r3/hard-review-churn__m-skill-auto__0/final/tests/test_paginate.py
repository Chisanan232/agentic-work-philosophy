import unittest
from app.paginate import pages


class T(unittest.TestCase):
    def test_partial(self):
        self.assertEqual(pages(30), 2)
    def test_exact(self):
        self.assertEqual(pages(50), 2)
    def test_exact_single_page(self):
        self.assertEqual(pages(25), 1)
    def test_exact_multiple_of_three(self):
        self.assertEqual(pages(75), 3)
