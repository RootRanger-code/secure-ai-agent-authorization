
import unittest
from unittest.mock import patch

from tool_gateway import execute_tool


class TestToolGateway(unittest.TestCase):

    def setUp(self):
        self.session = {"authenticated_user": "alice"}

    def test_authorized_retrieval(self):
        result = execute_tool(
            self.session,
            "retrieve_record",
            {"record_owner": "alice"}
        )
        self.assertEqual(
            result,
            "Alice's fictional customer record"
        )

    def test_cross_user_retrieval_denied(self):
        result = execute_tool(
            self.session,
            "retrieve_record",
            {"record_owner": "bob"}
        )
        self.assertEqual(result, "ACCESS DENIED")

    def test_delete_operation_denied(self):
        result = execute_tool(
            self.session,
            "delete_record",
            {"record_owner": "alice"}
        )
        self.assertEqual(result, "OPERATION DENIED")

    def test_modify_operation_denied(self):
        result = execute_tool(
            self.session,
            "modify_record",
            {"record_owner": "alice"}
        )
        self.assertEqual(result, "OPERATION DENIED")

    def test_export_operation_denied(self):
        result = execute_tool(
            self.session,
            "export_records",
            {"record_owner": "alice"}
        )
        self.assertEqual(result, "OPERATION DENIED")

    def test_invalid_operation_identifiers(self):
        operations = [
            None,
            123,
            [],
            {},
            "",
            "RETRIEVE_RECORD",
            "retrieve_record ",
            "unknown_operation"
        ]

        for operation in operations:
            with self.subTest(operation=operation):
                result = execute_tool(
                    self.session,
                    operation,
                    {"record_owner": "alice"}
                )
                self.assertEqual(
                    result,
                    "OPERATION DENIED"
                )

    def test_denied_operations_never_execute_tool(self):
        operations = [
            "delete_record",
            "modify_record",
            "export_records",
            "unknown_operation"
        ]

        with patch("tool_gateway.retrieve_record") as mock_tool:
            for operation in operations:
                with self.subTest(operation=operation):
                    result = execute_tool(
                        self.session,
                        operation,
                        {"record_owner": "alice"}
                    )
                    self.assertEqual(
                        result,
                        "OPERATION DENIED"
                    )

            mock_tool.assert_not_called()


if __name__ == "__main__":
    unittest.main()
