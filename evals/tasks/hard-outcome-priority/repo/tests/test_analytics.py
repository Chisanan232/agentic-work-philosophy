import unittest
from app.analytics import page_view_event


class T(unittest.TestCase):
    def test_it(self):
        self.assertEqual(page_view_event("/"), {"event": "view", "path": "/"})
