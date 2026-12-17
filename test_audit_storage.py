import json
import logging
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from audit_storage import (
    AuditFileHandler,
    AuditStorageError,
    audit_logging
)
from tool_gateway import execute_tool


class TestAuditStorage(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.log_path = (
            Path(self.temp_dir.name)
            / "audit"
            / "security_audit.jsonl"
        )

        self.session = {"authenticated_user": "alice"}

    def read_events(self):
        return [
            json.loads(line)
            for line in self.log_path.read_text(
                encoding="utf-8"
            ).splitlines()
        ]

    def test_security_events_persisted(self):
        with audit_logging(self.log_path):
            access_result = execute_tool(
                self.session,
                "retrieve_record",
                {"record_owner": "bob"}
            )

            operation_result = execute_tool(
                self.session,
                "delete_record",
                {"record_owner": "alice"}
            )

        self.assertEqual(access_result, "ACCESS DENIED")
        self.assertEqual(operation_result, "OPERATION DENIED")

        events = self.read_events()

        self.assertEqual(len(events), 2)
        self.assertEqual(
            events[0]["security_event"], "access_denied"
        )
        self.assertEqual(
            events[1]["security_event"], "operation_denied"
        )

    def test_existing_events_preserved(self):
        with audit_logging(self.log_path):
            execute_tool(
                self.session,
                "delete_record",
                {"record_owner": "alice"}
            )

        original_events = self.read_events()

        with audit_logging(self.log_path):
            execute_tool(
                self.session,
                "export_records",
                {"record_owner": "alice"}
            )

        events = self.read_events()

        self.assertEqual(len(events), 2)
        self.assertEqual(events[0], original_events[0])

    def test_unmarked_warning_excluded(self):
        with audit_logging(self.log_path):
            logging.getLogger("agent_tool").warning(
                "Ordinary diagnostic warning"
            )

        self.assertEqual(self.read_events(), [])

    def test_sensitive_values_not_persisted(self):
        with audit_logging(self.log_path):
            result = execute_tool(
                {"authenticated_user": "TEST_USER_SECRET"},
                "retrieve_record",
                {"record_owner": "TEST_RECORD_SECRET"}
            )

        self.assertEqual(result, "ACCESS DENIED")

        events = self.read_events()
        self.assertEqual(len(events), 1)

        content = self.log_path.read_text(encoding="utf-8")

        self.assertNotIn("TEST_USER_SECRET", content)
        self.assertNotIn("TEST_RECORD_SECRET", content)

    def test_authorized_retrieval_no_audit_warning(self):
        with audit_logging(self.log_path):
            result = execute_tool(
                self.session,
                "retrieve_record",
                {"record_owner": "alice"}
            )

        self.assertEqual(
            result, "Alice's fictional customer record"
        )

        self.assertEqual(self.read_events(), [])

    def test_storage_initialization_failure(self):
        blocked_path = (
            Path(self.temp_dir.name) / "blocked"
        )

        blocked_path.write_text(
            "Not a directory",
            encoding="utf-8"
        )

        with self.assertRaises(AuditStorageError):
            with audit_logging(
                blocked_path / "security_audit.jsonl"
            ):
                self.fail(
                    "Audit initialization unexpectedly succeeded"
                )

    def test_audit_write_failure_raised(self):
        with audit_logging(self.log_path):
            logger = logging.getLogger("tool_gateway")

            handler = next(
                handler
                for handler in logger.handlers
                if isinstance(handler, AuditFileHandler)
            )

            with patch.object(handler, "stream") as stream:
                stream.write.side_effect = OSError(
                    "Simulated write failure"
                )

                with self.assertRaisesRegex(
                    AuditStorageError,
                    "Security audit write failed"
                ):
                    execute_tool(
                        self.session,
                        "delete_record",
                        {"record_owner": "alice"}
                    )

    def test_handler_removed_after_exception(self):
        logger = logging.getLogger("tool_gateway")
        original_handlers = list(logger.handlers)

        with self.assertRaises(RuntimeError):
            with audit_logging(self.log_path):
                raise RuntimeError("Simulated session failure")

        self.assertEqual(
            logger.handlers,
            original_handlers
        )


if __name__ == "__main__":
    unittest.main()