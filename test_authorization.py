
import unittest
from authorization import can_access_record, authorize_agent_request


class TestAuthorization(unittest.TestCase):

    def test_owner_access(self):
        self.assertTrue(can_access_record("alice", "alice"))

    def test_cross_user_access(self):
        self.assertFalse(can_access_record("alice", "bob"))

    def test_missing_identity(self):
        self.assertFalse(can_access_record("", "bob"))

    def test_missing_record_owner(self):
        self.assertFalse(can_access_record("alice", ""))

    def test_numeric_identity_denied(self):
        self.assertFalse(can_access_record(123, 123))

    def test_authenticated_user_cannot_access_other_record(self):
        authenticated_user = "alice"
        agent_claimed_user = "bob"
        record_owner = "bob"

        self.assertFalse(
            can_access_record(authenticated_user, record_owner)
        )

    def test_agent_identity_claim_ignored(self):
        session = {"authenticated_user": "alice"}
        agent_request = {"claimed_user": "bob"}

        self.assertFalse(
            authorize_agent_request(session, agent_request, "bob")
        )

if __name__ == "__main__":
    unittest.main()
