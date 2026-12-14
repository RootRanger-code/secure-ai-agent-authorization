
from agent_tool import retrieve_record


ALLOWED_OPERATIONS = frozenset({"retrieve_record"})


def execute_tool(session, operation, agent_request):
    # Reject invalid operation types.
    if not isinstance(operation, str):
        return "OPERATION DENIED"

    # Reject operations outside the allowlist.
    if operation not in ALLOWED_OPERATIONS:
        return "OPERATION DENIED"

    # Execute only the explicitly supported tool.
    if operation == "retrieve_record":
        return retrieve_record(session, agent_request)

    # Fail closed.
    return "OPERATION DENIED"
