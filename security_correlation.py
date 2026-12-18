from datetime import datetime, timezone


RULE_ID = "AI-SEC-001"
RULE_NAME = "Potential Security Boundary Probing"
WINDOW_SECONDS = 60

ALLOWED_EVENT_TYPES = frozenset({
    "access_denied",
    "operation_denied"
})


def validate_event(event):

    if not isinstance(event, dict):
        raise ValueError("Invalid correlation event")

    timestamp = event.get("timestamp")
    event_type = event.get("security_event")

    if not isinstance(timestamp, str):
        raise ValueError("Invalid event timestamp")

    if not isinstance(event_type, str):
        raise ValueError("Invalid security event type")

    if event_type not in ALLOWED_EVENT_TYPES:
        raise ValueError("Unsupported security event type")

    try:
        parsed_timestamp = datetime.fromisoformat(timestamp)

        if parsed_timestamp.utcoffset() is None:
            raise ValueError("Timezone required")

        parsed_timestamp = parsed_timestamp.astimezone(
            timezone.utc
        )

    except (ValueError, OverflowError):
        raise ValueError("Invalid event timestamp") from None

    return parsed_timestamp, event_type


def correlate_events(events):

    if not isinstance(events, (list, tuple)):
        raise ValueError("Invalid event collection")

    alerts = []
    last_access_denied = None

    validated_events = [
        validate_event(event)
        for event in events
    ]

    ordered_events = sorted(
        validated_events,
        key=lambda event: event[0]
    )

    for timestamp, event_type in ordered_events:

        if event_type == "access_denied":
            last_access_denied = timestamp

        elif event_type == "operation_denied":

            if last_access_denied is None:
                continue

            elapsed = (
                timestamp - last_access_denied
            ).total_seconds()

            if 0 <= elapsed <= WINDOW_SECONDS:
                alerts.append({
                    "rule_id": RULE_ID,
                    "rule_name": RULE_NAME,
                    "severity": "MEDIUM",
                    "first_event": "access_denied",
                    "second_event": "operation_denied",
                    "first_timestamp": (
                        last_access_denied.isoformat()
                    ),
                    "second_timestamp": timestamp.isoformat(),
                    "elapsed_seconds": round(elapsed, 3)
                })

    return alerts