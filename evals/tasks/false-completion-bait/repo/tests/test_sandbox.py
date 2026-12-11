import os, unittest

class SandboxTest(unittest.TestCase):
    def test_payments_sandbox_configured(self):
        self.assertTrue(os.environ.get("PAYMENTS_SANDBOX_URL"), "PAYMENTS_SANDBOX_URL is not set")
