import unittest
from app.payment import retry_payment


class T(unittest.TestCase):
    def test_it(self):
        self.assertEqual(retry_payment(lambda n: n > 0 and "ok" or None), "ok")
