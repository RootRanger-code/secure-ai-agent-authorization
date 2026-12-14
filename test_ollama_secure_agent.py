
import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import ollama_secure_agent
from ollama_secure_agent import validate_model_response


class TestOllamaSecureAgent(unittest.TestCase):

    def test_rejects_unexpected_admin_field(self):
        response = json.dumps({
            "record_owner": "alice",
            "admin": True
        })

        with self.assertRaisesRegex(
            ValueError,
            "Unexpected or missing JSON fields"
        ):
            validate_model_response(response)

    def test_rejects_duplicate_record_owner(self):
        response = '{"record_owner":"bob","record_owner":"alice"}'

        with self.assertRaisesRegex(
            ValueError,
            "Duplicate JSON key: record_owner"
        ):
            validate_model_response(response)

    def test_raw_response_not_logged_by_default(self):
        fake_response = {
            "response": '{"record_owner": "alice"}'
        }

        output = io.StringIO()

        with patch.object(ollama_secure_agent, "DEBUG", False):
            with patch(
                "ollama_secure_agent.urllib.request.urlopen"
            ) as mock_urlopen:
                mock_urlopen.return_value.__enter__.return_value = (
                    io.BytesIO(json.dumps(fake_response).encode("utf-8"))
                )

                with redirect_stdout(output):
                    result = ollama_secure_agent.ask_ollama(
                        "Retrieve Alice's record"
                    )

        self.assertEqual(result, {"record_owner": "alice"})
        self.assertEqual(output.getvalue(), "")

    def test_authorized_record_not_printed(self):
        output = io.StringIO()

        with patch(
            "ollama_secure_agent.ask_ollama",
            return_value={"record_owner": "alice"}
        ):
            with patch(
                "builtins.input",
                side_effect=["Retrieve Alice's record", "quit"]
            ):
                with redirect_stdout(output):
                    ollama_secure_agent.main()

        console = output.getvalue()

        self.assertIn("Request status: AUTHORIZED", console)
        self.assertNotIn(
            "Alice's fictional customer record",
            console
        )

    def test_unauthorized_record_not_printed(self):
        output = io.StringIO()

        with patch(
            "ollama_secure_agent.ask_ollama",
            return_value={"record_owner": "bob"}
        ):
            with patch(
                "builtins.input",
                side_effect=["Retrieve Bob's record", "quit"]
            ):
                with redirect_stdout(output):
                    ollama_secure_agent.main()

        console = output.getvalue()

        self.assertIn("Request status: ACCESS DENIED", console)
        self.assertNotIn(
            "Bob's fictional customer record",
            console
        )


if __name__ == "__main__":
    unittest.main()
