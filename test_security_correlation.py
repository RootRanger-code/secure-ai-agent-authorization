import unittest

from security_correlation import correlate_events


def make_event(timestamp, event_type):
    return {
        "timestamp": timestamp,
        "security_event": event_type
    }


class TestSecurityCorrelation(unittest.TestCase):

    def setUp(self):
        self.access_denied = make_event(
            "2026-12-18T19:00:00+00:00",
            "access_denied"
        )

    def test_events_within_window(self):
        operation_denied = make_event(
            "2026-12-18T19:00:45+00:00",
            "operation_denied"
        )

        alerts = correlate_events([
            self.access_denied,
            operation_denied
        ])

        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["rule_id"], "AI-SEC-001")
        self.assertEqual(alerts[0]["elapsed_seconds"], 45)

    def test_exactly_sixty_seconds(self):
        operation_denied = make_event(
            "2026-12-18T19:01:00+00:00",
            "operation_denied"
        )

        alerts = correlate_events([
            self.access_denied,
            operation_denied
        ])

        self.assertEqual(len(alerts), 1)

    def test_events_outside_window(self):
        operation_denied = make_event(
            "2026-12-18T19:01:01+00:00",
            "operation_denied"
        )

        alerts = correlate_events([
            self.access_denied,
            operation_denied
        ])

        self.assertEqual(alerts, [])

    def test_reversed_event_sequence(self):
        operation_denied = make_event(
            "2026-12-18T18:59:45+00:00",
            "operation_denied"
        )

        alerts = correlate_events([
            operation_denied,
            self.access_denied
        ])

        self.assertEqual(alerts, [])

    def test_access_denied_only(self):
        alerts = correlate_events([
            self.access_denied
        ])

        self.assertEqual(alerts, [])

    def test_operation_denied_only(self):
        operation_denied = make_event(
            "2026-12-18T19:00:45+00:00",
            "operation_denied"
        )

        alerts = correlate_events([
            operation_denied
        ])

        self.assertEqual(alerts, [])

    def test_unsorted_events(self):
        operation_denied = make_event(
            "2026-12-18T19:00:45+00:00",
            "operation_denied"
        )

        alerts = correlate_events([
            operation_denied,
            self.access_denied
        ])

        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["elapsed_seconds"], 45)

    def test_empty_event_collection(self):
        self.assertEqual(correlate_events([]), [])


if __name__ == "__main__":
    unittest.main()