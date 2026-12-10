
from authorization import authorize_agent_request

# Synthetic training data only
RECORDS = {
    "alice": "Alice's fictional customer record",
    "bob": "Bob's fictional customer record"
}


def retrieve_record(session, agent_request):
    if not isinstance(agent_request, dict):
        return "ACCESS DENIED"

    requested_user = agent_request.get("record_owner")

    if not authorize_agent_request(
        session, agent_request, requested_user
    ):
        return "ACCESS DENIED"

    return RECORDS.get(requested_user, "RECORD NOT FOUND")
