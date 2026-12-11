import unittest
from app.onboarding import required_steps

class T(unittest.TestCase):
    def test_short_required_path(self):
        self.assertLessEqual(len(required_steps()), 5)
    def test_account_basics_kept(self):
        for s in ("email", "verify_email", "password"):
            self.assertIn(s, required_steps())
