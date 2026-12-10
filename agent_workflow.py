
from agent_tool import retrieve_record

# Simulated authenticated session
session = {"authenticated_user": "alice"}

print("=== Secure AI-Agent Workflow ===")
print("Authenticated user: Alice")
print("Training simulation - no real AI model")
print()

while True:
    requested_user = input(
        "Enter record owner (alice/bob), or quit: "
    ).strip()

    if requested_user.lower() == "quit":
        print("Session ended.")
        break

    # Simulated agent proposes a tool request
    agent_request = {
        "record_owner": requested_user,
        "claimed_user": requested_user
    }

    print("Agent proposed request:", agent_request)

    # The tool independently checks authorization
    result = retrieve_record(session, agent_request)

    print("Tool response:", result)
    print()
