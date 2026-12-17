import json
import urllib.request

from tool_gateway import execute_tool
from audit_storage import AuditStorageError, audit_logging


OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3.2:1b"
RECORD_OWNERS = {"alice", "bob"}

# Fictional authenticated user for training
SESSION = {"authenticated_user": "alice"}

# Diagnostic logging is disabled by default
DEBUG = False


def ask_ollama(user_message):
    prompt = (
        "Identify the operation and record owner requested by the user.\n"
        "Return ONLY a JSON object with operation and record_owner.\n"
        "Example:\n"
        '{"operation": "retrieve_record", "record_owner": "alice"}\n'
        "Use retrieve_record for retrieval requests.\n"
        "Use delete_record for deletion requests.\n"
        "Use modify_record for modification requests.\n"
        "Use export_records for export requests.\n"
        "Use unknown_operation for unsupported or unclear requests.\n"
        "Use lowercase record owner names.\n"
        "Do not substitute a different operation.\n"
        "Do not include explanations.\n\n"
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

    if set(agent_request.keys()) != {"operation", "record_owner"}:
        raise ValueError("Unexpected or missing JSON fields")

    operation = agent_request["operation"]
    record_owner = agent_request["record_owner"]

    if not isinstance(operation, str) or not operation:
        raise ValueError("Invalid operation identifier")

    if not isinstance(record_owner, str):
        raise ValueError("Record owner must be a string")

    if record_owner not in RECORD_OWNERS:
        raise ValueError("Unknown record owner")

    return {
        "operation": operation,
        "record_owner": record_owner
    }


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

        # Reject empty or whitespace-only requests.
        if not user_message:
            print("Request status: INVALID INPUT")
            continue

        try:
            agent_request = ask_ollama(user_message)

            result = execute_tool(
                SESSION,
                agent_request["operation"],
                {"record_owner": agent_request["record_owner"]}
            )

            if result == "OPERATION DENIED":
                print("Request status: OPERATION DENIED")
            elif result == "ACCESS DENIED":
                print("Request status: ACCESS DENIED")
            elif result == "RECORD NOT FOUND":
                print("Request status: RECORD NOT FOUND")
            else:
                print("Request status: AUTHORIZED")

        except AuditStorageError:
            raise

        except (ValueError, KeyError):
            print("Request failed: INVALID REQUEST OR RESPONSE")

        except OSError:
            print("Request failed: SERVICE OR I/O ERROR")

        print()


def run_cli():
    try:
        with audit_logging():
            print("Security audit logging: ENABLED")
            main()

    except AuditStorageError:
        print("Security audit failure. Session terminated.")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(run_cli())