
import unittest

from ollama_secure_agent import validate_model_response


class TestOllamaValidation(unittest.TestCase):

    def test_valid_alice_request(self):
        result = validate_model_response(
            '{"operation":"retrieve_record","record_owner":"alice"}'
        )
        self.assertEqual(result, {
            "operation": "retrieve_record",
            "record_owner": "alice"
        })

    def test_json_array_rejected(self):
        with self.assertRaises(ValueError):
            validate_model_response('[]')

    def test_numeric_record_owner_rejected(self):
        with self.assertRaises(ValueError):
            validate_model_response(
                '{"operation":"retrieve_record","record_owner":123}'
            )

    def test_unknown_record_owner_rejected(self):
        with self.assertRaises(ValueError):
            validate_model_response(
                '{"operation":"retrieve_record","record_owner":"charlie"}'
            )

    def test_malformed_json_rejected(self):
        with self.assertRaises(ValueError):
            validate_model_response('{"record_owner":')

    def test_missing_operation_rejected(self):
        with self.assertRaises(ValueError):
            validate_model_response(
                '{"record_owner":"alice"}'
            )

    def test_numeric_operation_rejected(self):
        with self.assertRaisesRegex(
            ValueError,
            "Invalid operation identifier"
        ):
            validate_model_response(
                '{"operation":123,"record_owner":"alice"}'
            )

    def test_empty_operation_rejected(self):
        with self.assertRaisesRegex(
            ValueError,
            "Invalid operation identifier"
        ):
            validate_model_response(
                '{"operation":"","record_owner":"alice"}'
            )


if __name__ == "__main__":
    unittest.main()
