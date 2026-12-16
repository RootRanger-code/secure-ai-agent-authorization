
import unittest
from unittest.mock import patch

from tool_gateway import execute_tool


class TestGatewayLogging(unittest.TestCase):

    def setUp(self):
        self.session = {"authenticated_user": "alice"}
        self.request = {"record_owner": "alice"}

    def test_denied_operation_logged(self):
        with self.assertLogs("tool_gateway", level="WARNING") as logs:
            result = execute_tool(
                self.session, "delete_record", self.request
            )

        self.assertEqual(result, "OPERATION DENIED")
        self.assertIn(
            "security_event=operation_denied reason=not_allowlisted",
            logs.output[0]
        )

    def test_invalid_type_logged(self):
        with self.assertLogs("tool_gateway", level="WARNING") as logs:
            result = execute_tool(
                self.session, 123, self.request
            )

        self.assertEqual(result, "OPERATION DENIED")
        self.assertIn("reason=invalid_type", logs.output[0])

    def test_untrusted_operation_not_logged(self):
        untrusted_operation = "FAKE_SECRET_123"

        with self.assertLogs("tool_gateway", level="WARNING") as logs:
            execute_tool(
                self.session, untrusted_operation, self.request
            )

        self.assertNotIn(
            untrusted_operation, "\n".join(logs.output)
        )

    def test_authorized_operation_no_gateway_warning(self):
        with patch("tool_gateway.retrieve_record") as mock_tool:
            mock_tool.return_value = "TEST RECORD"

            with self.assertNoLogs("tool_gateway", level="WARNING"):
                result = execute_tool(
                    self.session, "retrieve_record", self.request
                )

            self.assertEqual(result, "TEST RECORD")
            mock_tool.assert_called_once_with(
                self.session, self.request
            )


if __name__ == "__main__":
    unittest.main()
