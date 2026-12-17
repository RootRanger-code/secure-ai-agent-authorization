import json
import logging

from datetime import datetime, timezone


ALLOWED_EVENTS = {
    "access_denied": frozenset({
        "invalid_request",
        "authorization_failed"
    }),
    "operation_denied": frozenset({
        "invalid_type",
        "not_allowlisted",
        "unsupported_operation"
    })
}

ALLOWED_COMPONENTS = frozenset({
    "agent_tool",
    "tool_gateway"
})


def log_security_event(logger, event, reason, component):
    if not all(
        isinstance(value, str)
        for value in (event, reason, component)
    ):
        raise ValueError("Invalid security event fields")

    if event not in ALLOWED_EVENTS:
        raise ValueError("Unsupported security event")

    if reason not in ALLOWED_EVENTS[event]:
        raise ValueError("Unsupported security event reason")

    if component not in ALLOWED_COMPONENTS:
        raise ValueError("Unsupported security component")

    payload = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "severity": "WARNING",
        "security_event": event,
        "reason": reason,
        "component": component
    }

    logger.warning(
        json.dumps(payload, separators=(",", ":")),
        extra={"security_audit_event": True}
    )