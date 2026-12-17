import io
import json
import tempfile
import unittest

from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import ollama_secure_agent

from audit_storage import AuditStorageError, audit_logging


class TestCLIAudit(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.log_path = (
            Path(self.temp_dir.name)
            / "security_audit.jsonl"
        )

    def test_startup_failure_prevents_session(self):
        output = io.StringIO()

        with patch(
            "ollama_secure_agent.audit_logging",
            side_effect=AuditStorageError(
                "Simulated initialization failure"
            )
        ):
            with patch(
                "ollama_secure_agent.main"
            ) as mock_main:
                with redirect_stdout(output):
                    exit_code = ollama_secure_agent.run_cli()

        self.assertEqual(exit_code, 1)
        mock_main.assert_not_called()

        self.assertIn(
            "Security audit failure. Session terminated.",
            output.getvalue()
        )

    def test_write_failure_terminates_session(self):
        output = io.StringIO()

        with patch(
            "ollama_secure_agent.audit_logging",
            side_effect=lambda: audit_logging(self.log_path)
        ):
            with patch(
                "builtins.input",
                side_effect=["Retrieve Bob's record", "quit"]
            ) as mock_input:
                with patch(
                    "ollama_secure_agent.ask_ollama",
                    return_value={
                        "operation": "retrieve_record",
                        "record_owner": "bob"
                    }
                ):
                    with patch(
                        "ollama_secure_agent.execute_tool",
                        side_effect=AuditStorageError(
                            "Simulated write failure"
                        )
                    ):
                        with redirect_stdout(output):
                            exit_code = (
                                ollama_secure_agent.run_cli()
                            )

        self.assertEqual(exit_code, 1)
        self.assertEqual(mock_input.call_count, 1)

        self.assertIn(
            "Security audit failure. Session terminated.",
            output.getvalue()
        )

        self.assertNotIn(
            "Simulated write failure",
            output.getvalue()
        )

    def test_cli_persists_denied_request(self):
        output = io.StringIO()

        with patch(
            "ollama_secure_agent.audit_logging",
            side_effect=lambda: audit_logging(self.log_path)
        ):
            with patch(
                "builtins.input",
                side_effect=["Retrieve Bob's record", "quit"]
            ):
                with patch(
                    "ollama_secure_agent.ask_ollama",
                    return_value={
                        "operation": "retrieve_record",
                        "record_owner": "bob"
                    }
                ):
                    with redirect_stdout(output):
                        exit_code = ollama_secure_agent.run_cli()

        self.assertEqual(exit_code, 0)

        self.assertIn(
            "Request status: ACCESS DENIED",
            output.getvalue()
        )

        events = [
            json.loads(line)
            for line in self.log_path.read_text(
                encoding="utf-8"
            ).splitlines()
        ]

        self.assertEqual(len(events), 1)

        self.assertEqual(
            events[0]["security_event"],
            "access_denied"
        )

        self.assertEqual(
            events[0]["reason"],
            "authorization_failed"
        )


if __name__ == "__main__":
    unittest.main()