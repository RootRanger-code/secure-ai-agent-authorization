import json
import unittest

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


if __name__ == "__main__":
    unittest.main()