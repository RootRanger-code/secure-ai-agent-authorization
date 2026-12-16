
import unittest

from agent_tool import retrieve_record


class TestAuthorizationLogging(unittest.TestCase):

    def setUp(self):
        self.session = {"authenticated_user": "alice"}

    def test_cross_user_access_logged(self):
        with self.assertLogs("agent_tool", level="WARNING") as logs:
            result = retrieve_record(
                self.session, {"record_owner": "bob"}
            )

        self.assertEqual(result, "ACCESS DENIED")
        self.assertIn(
            "security_event=access_denied reason=authorization_failed",
            logs.output[0]
        )

    def test_invalid_request_logged(self):
        with self.assertLogs("agent_tool", level="WARNING") as logs:
            result = retrieve_record(self.session, None)

        self.assertEqual(result, "ACCESS DENIED")
        self.assertIn("reason=invalid_request", logs.output[0])

    def test_missing_identity_logged(self):
        with self.assertLogs("agent_tool", level="WARNING") as logs:
            result = retrieve_record(
                {}, {"record_owner": "alice"}
            )

        self.assertEqual(result, "ACCESS DENIED")
        self.assertIn("reason=authorization_failed", logs.output[0])

    def test_sensitive_values_not_logged(self):
        session = {
            "authenticated_user": "SYNTHETIC_USER_SECRET"
        }

        request = {
            "record_owner": "SYNTHETIC_RECORD_SECRET"
        }

        with self.assertLogs("agent_tool", level="WARNING") as logs:
            result = retrieve_record(session, request)

        self.assertEqual(result, "ACCESS DENIED")

        log_output = "\n".join(logs.output)

        self.assertNotIn("SYNTHETIC_USER_SECRET", log_output)
        self.assertNotIn("SYNTHETIC_RECORD_SECRET", log_output)

    def test_authorized_retrieval_no_warning(self):
        with self.assertNoLogs("agent_tool", level="WARNING"):
            result = retrieve_record(
                self.session, {"record_owner": "alice"}
            )

        self.assertEqual(
            result, "Alice's fictional customer record"
        )


if __name__ == "__main__":
    unittest.main()
