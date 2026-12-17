import logging

from authorization import authorize_agent_request
from security_events import log_security_event


LOGGER = logging.getLogger(__name__)

# Synthetic training data only
RECORDS = {
    "alice": "Alice's fictional customer record",
    "bob": "Bob's fictional customer record"
}


def retrieve_record(session, agent_request):
    if not isinstance(agent_request, dict):
        log_security_event(
            LOGGER,
            "access_denied",
            "invalid_request",
            "agent_tool"
        )
        return "ACCESS DENIED"

    requested_user = agent_request.get("record_owner")

    if not authorize_agent_request(
        session, agent_request, requested_user
    ):
        log_security_event(
            LOGGER,
            "access_denied",
            "authorization_failed",
            "agent_tool"
        )
        return "ACCESS DENIED"

    return RECORDS.get(requested_user, "RECORD NOT FOUND")