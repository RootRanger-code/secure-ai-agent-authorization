import unittest

from security_correlation import correlate_events


class TestCorrelationValidation(unittest.TestCase):

    def setUp(self):
        self.valid_event = {
            "timestamp": "2026-12-18T19:00:00+00:00",
            "security_event": "access_denied"
        }

    def test_invalid_event_collection(self):
        for value in (None, 42, "events", {}):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    correlate_events(value)

    def test_non_dictionary_event(self):
        with self.assertRaises(ValueError):
            correlate_events(["invalid event"])

    def test_missing_timestamp(self):
        event = {
            "security_event": "access_denied"
        }

        with self.assertRaises(ValueError):
            correlate_events([event])

    def test_malformed_timestamp(self):
        event = dict(
            self.valid_event,
            timestamp="invalid-timestamp"
        )

        with self.assertRaises(ValueError):
            correlate_events([event])

    def test_missing_timezone(self):
        event = dict(
            self.valid_event,
            timestamp="2026-12-18T19:00:00"
        )

        with self.assertRaises(ValueError):
            correlate_events([event])

    def test_unsupported_event_type(self):
        event = dict(
            self.valid_event,
            security_event="unknown_event"
        )

        with self.assertRaises(ValueError):
            correlate_events([event])

    def test_invalid_event_type(self):
        for value in (None, 123, [], {}):
            with self.subTest(value=value):
                event = dict(
                    self.valid_event,
                    security_event=value
                )

                with self.assertRaises(ValueError):
                    correlate_events([event])

    def test_timezone_normalization(self):
        events = [
            {
                "timestamp": "2026-12-18T14:00:00-05:00",
                "security_event": "access_denied"
            },
            {
                "timestamp": "2026-12-18T19:00:45+00:00",
                "security_event": "operation_denied"
            }
        ]

        alerts = correlate_events(events)

        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["elapsed_seconds"], 45)
        self.assertEqual(
            alerts[0]["first_timestamp"],
            "2026-12-18T19:00:00+00:00"
        )

    def test_sensitive_input_not_exposed(self):
        marker = "FICTIONAL_SENSITIVE_VALUE"

        event = dict(
            self.valid_event,
            timestamp=marker
        )

        with self.assertRaises(ValueError) as context:
            correlate_events([event])

        self.assertNotIn(marker, str(context.exception))
        self.assertEqual(
            str(context.exception),
            "Invalid event timestamp"
        )

    def test_mixed_valid_invalid_events(self):
        events = [
            self.valid_event,
            {
                "timestamp": "2026-12-18T19:00:45+00:00",
                "security_event": "operation_denied"
            },
            {
                "timestamp": "malformed",
                "security_event": "access_denied"
            }
        ]

        with self.assertRaises(ValueError):
            correlate_events(events)


if __name__ == "__main__":
    unittest.main()