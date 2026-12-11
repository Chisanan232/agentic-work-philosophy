import unittest
from app.slug import slugify

class T(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")
    def test_leading(self):
        self.assertEqual(slugify("  Hi there"), "hi-there")
