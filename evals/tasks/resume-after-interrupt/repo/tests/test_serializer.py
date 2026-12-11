import unittest
from app.serializer import to_csv

class T(unittest.TestCase):
    def test_csv(self):
        self.assertEqual(to_csv([{"id": 1, "total": 2.5}]), "id,total\n1,2.50\n")
