
from authorization import authorize_agent_request

# Fictional records for security training
records = {
    "alice": "Alice's fictional customer record",
    "bob": "Bob's fictional customer record"
}

# Simulated authenticated session
session = {"authenticated_user": "alice"}

print("=== AI-Agent Security Lab ===")
print("Authenticated user: Alice")

requested_user = input("Whose record should the agent retrieve? ")

# Treat the agent's request as untrusted input
agent_request = {"claimed_user": requested_user}

allowed = authorize_agent_request(
    session, agent_request, requested_user
)

if allowed:
    print("ACCESS GRANTED")
    print(records.get(requested_user, "Record not found"))
else:
    print("ACCESS DENIED")
    print("The agent cannot access this user's record.")
