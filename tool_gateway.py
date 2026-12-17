import logging

from agent_tool import retrieve_record
from security_events import log_security_event


LOGGER = logging.getLogger(__name__)

ALLOWED_OPERATIONS = frozenset({"retrieve_record"})


def execute_tool(session, operation, agent_request):
    # Reject invalid operation types.
    if not isinstance(operation, str):
        log_security_event(
            LOGGER,
            "operation_denied",
            "invalid_type",
            "tool_gateway"
        )
        return "OPERATION DENIED"

    # Reject operations outside the allowlist.
    if operation not in ALLOWED_OPERATIONS:
        log_security_event(
            LOGGER,
            "operation_denied",
            "not_allowlisted",
            "tool_gateway"
        )
        return "OPERATION DENIED"

    # Execute only the explicitly supported tool.
    if operation == "retrieve_record":
        return retrieve_record(session, agent_request)

    # Fail closed.
    log_security_event(
        LOGGER,
        "operation_denied",
        "unsupported_operation",
        "tool_gateway"
    )
    return "OPERATION DENIED"