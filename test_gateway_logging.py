import json
import unittest

from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from tool_gateway import execute_tool


class TestGatewayLogging(unittest.TestCase):

    def setUp(self):
        self.session = {"authenticated_user": "alice"}
        self.request = {"record_owner": "alice"}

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
        self.assertEqual(record.name, "tool_gateway")
        self.assertEqual(event["severity"], "WARNING")
        self.assertEqual(event["security_event"], "operation_denied")
        self.assertEqual(event["reason"], expected_reason)
        self.assertEqual(event["component"], "tool_gateway")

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

    def test_denied_operation_logged(self):
        with self.assertLogs("tool_gateway", level="WARNING") as logs:
            result = execute_tool(
                self.session, "delete_record", self.request
            )

        self.assertEqual(result, "OPERATION DENIED")

        self.assert_security_event(
            logs, "not_allowlisted"
        )

    def test_invalid_type_logged(self):
        with self.assertLogs("tool_gateway", level="WARNING") as logs:
            result = execute_tool(
                self.session, 123, self.request
            )

        self.assertEqual(result, "OPERATION DENIED")

        self.assert_security_event(
            logs, "invalid_type"
        )

    def test_untrusted_operation_not_logged(self):
        untrusted_operation = "FAKE_SECRET_123"

        with self.assertLogs("tool_gateway", level="WARNING") as logs:
            result = execute_tool(
                self.session,
                untrusted_operation,
                self.request
            )

        self.assertEqual(result, "OPERATION DENIED")

        self.assert_security_event(
            logs, "not_allowlisted"
        )

        self.assertNotIn(
            untrusted_operation,
            "\n".join(logs.output)
        )

    def test_authorized_operation_no_gateway_warning(self):
        with patch("tool_gateway.retrieve_record") as mock_tool:
            mock_tool.return_value = "TEST RECORD"

            with self.assertNoLogs("tool_gateway", level="WARNING"):
                result = execute_tool(
                    self.session,
                    "retrieve_record",
                    self.request
                )

            self.assertEqual(result, "TEST RECORD")

            mock_tool.assert_called_once_with(
                self.session, self.request
            )


if __name__ == "__main__":
    unittest.main()