import json
import logging
import unittest

from datetime import datetime, timedelta, timezone

from security_events import log_security_event


class TestSecurityEvents(unittest.TestCase):

    def setUp(self):
        self.logger = logging.getLogger("security_events_test")

    def test_valid_structured_event(self):
        with self.assertLogs(self.logger, level="WARNING") as logs:
            log_security_event(
                self.logger,
                "access_denied",
                "authorization_failed",
                "agent_tool"
            )

        self.assertEqual(len(logs.records), 1)

        event = json.loads(logs.records[0].getMessage())

        self.assertEqual(
            set(event),
            {
                "timestamp",
                "severity",
                "security_event",
                "reason",
                "component"
            }
        )

        self.assertEqual(event["security_event"], "access_denied")
        self.assertEqual(event["reason"], "authorization_failed")
        self.assertEqual(event["component"], "agent_tool")
        self.assertEqual(event["severity"], "WARNING")
        self.assertEqual(logs.records[0].levelname, "WARNING")

    def test_utc_timestamp(self):
        with self.assertLogs(self.logger, level="WARNING") as logs:
            log_security_event(
                self.logger,
                "operation_denied",
                "not_allowlisted",
                "tool_gateway"
            )

        event = json.loads(logs.records[0].getMessage())
        timestamp = datetime.fromisoformat(event["timestamp"])

        self.assertEqual(timestamp.utcoffset(), timedelta(0))

        self.assertLess(
            abs(datetime.now(timezone.utc) - timestamp),
            timedelta(seconds=60)
        )

    def test_unknown_event_rejected(self):
        with self.assertNoLogs(self.logger, level="WARNING"):
            with self.assertRaises(ValueError):
                log_security_event(
                    self.logger,
                    "unknown_event",
                    "authorization_failed",
                    "agent_tool"
                )

    def test_unknown_reason_rejected(self):
        with self.assertNoLogs(self.logger, level="WARNING"):
            with self.assertRaises(ValueError):
                log_security_event(
                    self.logger,
                    "access_denied",
                    "unknown_reason",
                    "agent_tool"
                )

    def test_unknown_component_rejected(self):
        with self.assertNoLogs(self.logger, level="WARNING"):
            with self.assertRaises(ValueError):
                log_security_event(
                    self.logger,
                    "access_denied",
                    "authorization_failed",
                    "unknown_component"
                )

    def test_invalid_field_types_rejected(self):
        cases = [
            (123, "authorization_failed", "agent_tool"),
            ("access_denied", None, "agent_tool"),
            ("access_denied", "authorization_failed", [])
        ]

        for event, reason, component in cases:
            with self.subTest(
                event=event,
                reason=reason,
                component=component
            ):
                with self.assertNoLogs(self.logger, level="WARNING"):
                    with self.assertRaises(ValueError):
                        log_security_event(
                            self.logger,
                            event,
                            reason,
                            component
                        )

    def test_event_reason_mismatch_rejected(self):
        with self.assertNoLogs(self.logger, level="WARNING"):
            with self.assertRaises(ValueError):
                log_security_event(
                    self.logger,
                    "access_denied",
                    "not_allowlisted",
                    "agent_tool"
                )

    def test_log_injection_rejected(self):
        injected_reason = (
            "authorization_failed\n"
            "FAKE_SECURITY_EVENT"
        )

        with self.assertNoLogs(self.logger, level="WARNING"):
            with self.assertRaises(ValueError):
                log_security_event(
                    self.logger,
                    "access_denied",
                    injected_reason,
                    "agent_tool"
                )


if __name__ == "__main__":
    unittest.main()