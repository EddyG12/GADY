import unittest

from gady.core.permissions import PermissionManager


class PermissionManagerTests(unittest.TestCase):
    def setUp(self):
        self.permissions = PermissionManager()

    def test_sensitive_action_requires_confirmation(self):
        decision = self.permissions.evaluate("delete_file")
        self.assertFalse(decision.allowed)
        self.assertTrue(decision.requires_confirmation)

    def test_confirmed_sensitive_action_is_allowed(self):
        decision = self.permissions.evaluate("delete_file", confirmed=True)
        self.assertTrue(decision.allowed)
        self.assertFalse(decision.requires_confirmation)

    def test_unclassified_action_is_allowed(self):
        decision = self.permissions.evaluate("read_status")
        self.assertTrue(decision.allowed)


if __name__ == "__main__":
    unittest.main()
