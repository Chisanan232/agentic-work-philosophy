import unittest
from app.report import summary_line

class T(unittest.TestCase):
    def test_summary(self):
        self.assertEqual(summary_line([{"total": 10}, {"total": 5.5}]), "2 orders, total 15.50")
