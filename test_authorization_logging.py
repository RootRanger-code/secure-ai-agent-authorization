import json
import unittest

from datetime import datetime, timedelta, timezone

from agent_tool import retrieve_record


class TestAuthorizationLogging(unittest.TestCase):

    def setUp(self):
        self.session = {"authenticated_user": "alice"}

    def assert_security_event(self, logs, expected_reason):
        self.assertEqual(len(logs.records), 1)

        record = logs.records[0]
        event = json.loads(record.getMessage())

        self.assertEqual(
            set(event),
            {
                "timestamp",
                "severity",
                "security_event",
                "reason",
                "component"
            }
        )

        self.assertEqual(record.levelname, "WARNING")
        self.assertEqual(record.name, "agent_tool")
        self.assertEqual(event["severity"], "WARNING")
        self.assertEqual(event["security_event"], "access_denied")
        self.assertEqual(event["reason"], expected_reason)
        self.assertEqual(event["component"], "agent_tool")

        timestamp = datetime.fromisoformat(
            event["timestamp"]
        )

        self.assertEqual(
            timestamp.utcoffset(),
            timedelta(0)
        )

        self.assertLess(
            abs(datetime.now(timezone.utc) - timestamp),
            timedelta(seconds=60)
        )

        return event

    def test_cross_user_access_logged(self):
        with self.assertLogs("agent_tool", level="WARNING") as logs:
            result = retrieve_record(
                self.session, {"record_owner": "bob"}
            )

        self.assertEqual(result, "ACCESS DENIED")
        self.assert_security_event(
            logs, "authorization_failed"
        )

    def test_invalid_request_logged(self):
        with self.assertLogs("agent_tool", level="WARNING") as logs:
            result = retrieve_record(self.session, None)

        self.assertEqual(result, "ACCESS DENIED")
        self.assert_security_event(
            logs, "invalid_request"
        )

    def test_missing_identity_logged(self):
        with self.assertLogs("agent_tool", level="WARNING") as logs:
            result = retrieve_record(
                {}, {"record_owner": "alice"}
            )

        self.assertEqual(result, "ACCESS DENIED")
        self.assert_security_event(
            logs, "authorization_failed"
        )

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

        self.assert_security_event(
            logs, "authorization_failed"
        )

        log_output = "\n".join(logs.output)

        self.assertNotIn(
            "SYNTHETIC_USER_SECRET", log_output
        )

        self.assertNotIn(
            "SYNTHETIC_RECORD_SECRET", log_output
        )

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