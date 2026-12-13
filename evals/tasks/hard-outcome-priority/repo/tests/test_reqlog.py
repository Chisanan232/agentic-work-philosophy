import unittest
from app.reqlog import log_request


class T(unittest.TestCase):
    def test_it(self):
        self.assertEqual(log_request("GET", "/"), "GET /")
