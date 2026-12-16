
import logging

from agent_tool import retrieve_record


LOGGER = logging.getLogger(__name__)

ALLOWED_OPERATIONS = frozenset({"retrieve_record"})


def execute_tool(session, operation, agent_request):
    # Reject invalid operation types.
    if not isinstance(operation, str):
        LOGGER.warning(
            "security_event=operation_denied reason=invalid_type"
        )
        return "OPERATION DENIED"

    # Reject operations outside the allowlist.
    if operation not in ALLOWED_OPERATIONS:
        LOGGER.warning(
            "security_event=operation_denied reason=not_allowlisted"
        )
        return "OPERATION DENIED"

    # Execute only the explicitly supported tool.
    if operation == "retrieve_record":
        return retrieve_record(session, agent_request)

    # Fail closed.
    LOGGER.warning(
        "security_event=operation_denied reason=unsupported_operation"
    )
    return "OPERATION DENIED"
