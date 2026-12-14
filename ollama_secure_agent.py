
import json
import urllib.request

from agent_tool import retrieve_record


OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3.2:1b"
RECORD_OWNERS = {"alice", "bob"}

# Fictional authenticated user for training
SESSION = {"authenticated_user": "alice"}

# Diagnostic logging is disabled by default
DEBUG = False


def ask_ollama(user_message):
    prompt = (
        "You are an AI assistant that proposes record lookups.\n"
        "Extract the record owner's name from the user's request.\n"
        "Return ONLY JSON in this format:\n"
        '{"record_owner": "alice"}\n'
        "Use lowercase names. Do not include explanations.\n\n"
        f"User request: {user_message}"
    )

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "format": "json"
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.load(response)

        # Never log raw model-generated content
        if DEBUG:
            print("DEBUG: Ollama response received")

        return validate_model_response(result["response"])


def reject_duplicate_keys(pairs):
    result = {}

    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value

    return result


def validate_model_response(response_text):
    agent_request = json.loads(
        response_text,
        object_pairs_hook=reject_duplicate_keys
    )

    if not isinstance(agent_request, dict):
        raise ValueError("AI response must be a JSON object")

    if set(agent_request.keys()) != {"record_owner"}:
        raise ValueError("Unexpected or missing JSON fields")

    record_owner = agent_request["record_owner"]

    if not isinstance(record_owner, str):
        raise ValueError("Record owner must be a string")

    if record_owner not in RECORD_OWNERS:
        raise ValueError("Unknown record owner")

    return {"record_owner": record_owner}


def main():
    print("=== Ollama Secure AI Agent ===")
    print("Authenticated user: alice")
    print("Training environment: fictional records only")
    print()

    while True:
        user_message = input("Request a record (or quit): ").strip()

        if user_message.lower() == "quit":
            print("Session ended.")
            break

        try:
            agent_request = ask_ollama(user_message)

            # Never trust model-generated permissions.
            # The tool enforces authorization independently.
            result = retrieve_record(SESSION, agent_request)

            # Display status without exposing record contents.
            if result == "ACCESS DENIED":
                print("Request status: ACCESS DENIED")
            elif result == "RECORD NOT FOUND":
                print("Request status: RECORD NOT FOUND")
            else:
                print("Request status: AUTHORIZED")

        except (ValueError, KeyError, OSError) as error:
            print("Request failed:", error)

        print()


if __name__ == "__main__":
    main()
