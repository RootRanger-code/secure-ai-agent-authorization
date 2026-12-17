import io
import unittest

from contextlib import redirect_stdout
from unittest.mock import patch

import ollama_secure_agent


class TestErrorReporting(unittest.TestCase):

    def check_safe_error(self, error, expected_message):
        output = io.StringIO()

        with patch(
            "ollama_secure_agent.ask_ollama",
            side_effect=error
        ):
            with patch(
                "ollama_secure_agent.execute_tool"
            ) as mock_tool:
                with patch(
                    "builtins.input",
                    side_effect=["Test request", "quit"]
                ):
                    with redirect_stdout(output):
                        ollama_secure_agent.main()

        console = output.getvalue()

        self.assertNotIn("SYNTHETIC_SECRET", console)
        self.assertIn(expected_message, console)
        self.assertIn("Session ended.", console)

        mock_tool.assert_not_called()

    def test_value_error_details_not_exposed(self):
        self.check_safe_error(
            ValueError("SYNTHETIC_SECRET_MODEL_DATA"),
            "Request failed: INVALID REQUEST OR RESPONSE"
        )

    def test_key_error_details_not_exposed(self):
        self.check_safe_error(
            KeyError("SYNTHETIC_SECRET_FIELD"),
            "Request failed: INVALID REQUEST OR RESPONSE"
        )

    def test_os_error_details_not_exposed(self):
        self.check_safe_error(
            OSError("SYNTHETIC_SECRET_INTERNAL_PATH"),
            "Request failed: SERVICE OR I/O ERROR"
        )


if __name__ == "__main__":
    unittest.main()