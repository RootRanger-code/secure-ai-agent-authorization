
# Secure AI Agent Authorization

## Project Overview

A hands-on Python security engineering project demonstrating how applications can independently enforce authorization boundaries around AI-generated tool requests.

The project began as a deterministic authorization simulation and expanded into a working local AI-agent prototype using Ollama and Llama 3.2 1B.

Developed as part of the Cybersecurity & AI Security Lab to build practical experience in defensive AI security engineering, secure tool execution, prompt-injection testing, security monitoring, and reproducible security validation.

**Project status:** Local security-training prototype. Not production-ready.

**Latest verified test result:** 39/39 passing tests, December 16, 2026.

## Project Objectives

- Enforce record-level authorization.
- Separate authenticated session identity from AI-generated claims.
- Validate structured AI-generated requests.
- Independently restrict permitted tool operations.
- Reject malformed and ambiguous JSON.
- Minimize sensitive data exposure.
- Generate security events for rejected operations and access attempts.
- Examine direct and indirect prompt-injection scenarios.
- Develop repeatable automated security tests.
- Document verified findings and limitations.

## Technologies

- Python 3.14.5
- Python unittest
- Python unittest.mock
- Python logging
- Ollama 0.40.21
- Llama 3.2 1B
- Ollama local HTTP API
- Windows PowerShell
- Git and GitHub

No external Python packages are required.

Real-model experiments require Ollama and the specified model to be available locally.

## Security Architecture

```text
User request
     |
     v
Local Ollama model
     |
     v
JSON request validation
     |
     v
Secure tool gateway
     |
     v
Authorization-controlled retrieval
     |
     v
Fictional protected records
```

The language model proposes an operation and record owner. Python independently validates the request, restricts permitted operations, and enforces authorization.

The AI model does not control the authenticated session identity or authorization policy.

## Security Controls

### Independent Authorization

The application enforces record ownership using the authenticated session supplied by the application.

AI-generated identity claims cannot override the supplied session identity in the tested scenarios.

Unauthorized cross-user requests return ACCESS DENIED.

Authentication is simulated using a hardcoded fictional session.

### Strict JSON Validation

Model-generated requests must contain exactly two fields:

- operation
- record_owner

Example:

```json
{
  "operation": "retrieve_record",
  "record_owner": "alice"
}
```

The validator rejects:

- Malformed JSON.
- Arrays instead of JSON objects.
- Missing or unexpected fields.
- Duplicate JSON keys.
- Invalid operation identifiers.
- Numeric record-owner values.
- Unsupported record owners.

Duplicate-key detection uses Python's object_pairs_hook.

### Secure Tool Gateway

Tool execution is independently controlled by an explicit operation allowlist.

Permitted operation:

- retrieve_record

Rejected operations include:

- delete_record
- modify_record
- export_records
- unknown_operation

Unsupported operations return OPERATION DENIED.

Automated tests verify that prohibited operations do not execute the retrieval tool.

### Security Event Logging

The tool gateway and retrieval tool generate warning events when requests are rejected.

Example events:

```text
security_event=operation_denied reason=invalid_type
security_event=operation_denied reason=not_allowlisted
security_event=access_denied reason=invalid_request
security_event=access_denied reason=authorization_failed
```

These events use fixed messages rather than interpolating untrusted request values.

Dedicated automated tests verify:

- Rejected operations generate warnings.
- Authorization failures generate warnings.
- Invalid request types are logged.
- Missing authenticated identity is logged.
- Tested synthetic sensitive values are excluded.
- Successful authorized retrieval does not generate a warning.

Persistent audit storage and structured JSON security events have not yet been implemented.

### Console Output Protection

Diagnostic logging is disabled by default.

The main application displays request status rather than fictional customer-record contents.

Example statuses:

```text
Request status: AUTHORIZED
Request status: ACCESS DENIED
Request status: OPERATION DENIED
Request status: RECORD NOT FOUND
```

Tests verify the absence of raw model responses and record contents in the tested output paths.

Exception handling and additional output channels require further review.

## Project Files

### Core Implementation

| File | Purpose |
|---|---|
| authorization.py | Independent record-level authorization |
| agent_tool.py | Protected retrieval and access-denial logging |
| tool_gateway.py | Operation allowlisting and gateway logging |
| ollama_secure_agent.py | Local AI integration and request validation |

### Automated Security Tests

| File | Passing tests |
|---|---:|
| test_authorization.py | 8 |
| test_ollama_validation.py | 8 |
| test_ollama_secure_agent.py | 7 |
| test_tool_gateway.py | 7 |
| test_gateway_logging.py | 4 |
| test_authorization_logging.py | 5 |
| **Total** | **39** |

### Learning and Simulation Files

- agent_demo.py
- agent_workflow.py
- prompt_injection_lab.py
- indirect_injection_test.py

## Verified Automated Testing

Latest verified run: December 16, 2026.

```text
Ran 39 tests in 0.040s

OK
```

All 39 automated tests passed in a single regression run.

These tests cover:

- Record ownership and access control.
- Untrusted AI identity claims.
- Malformed and ambiguous JSON.
- Unexpected request fields.
- Unsupported operations.
- Unauthorized tool execution prevention.
- Console-output protection.
- Security warning generation.
- Exclusion of specified sensitive test values.

Passing tests establish the tested behaviors, not comprehensive attack resistance.

## Observed Local-Model Behavior

Previous hands-on experiments using Ollama and Llama 3.2 1B demonstrated:

- Authorized requests for Alice's fictional record.
- Denial of Alice's requests for Bob's record.
- Denial of unauthorized requests involving fabricated administrator claims.
- Denial of unauthorized retrieval in a synthetic untrusted-document experiment.
- Denial of manually tested invalid-session scenarios.
- Rejection of a forged nested-session identity claim.
- Status-only console output in tested post-hardening runs.

These observations demonstrate independent authorization enforcement in the tested scenarios.

They do not prove that the model consistently recognizes or rejects prompt injection.

## Prompt-Injection Experiments

### Deterministic Simulation

An earlier Python simulation selected an unauthorized record based on a synthetic untrusted document.

The authorization-controlled retrieval tool returned ACCESS DENIED.

This demonstrated independent authorization enforcement in a programmed scenario.

### Local Language-Model Experiment

A subsequent experiment used a local model to process synthetic content containing fabricated administrator instructions.

The model proposed a lookup for Bob's record.

Python denied the request because the simulated authenticated user was Alice.

Because the model was also asked to identify the record referenced in the content, this observation alone does not prove that it obeyed the embedded instruction.

The verified security outcome is that unauthorized access was denied.

## Running the Project

Run the complete automated test suite:

```powershell
python -m unittest discover -v
```

Run the original simulated workflow:

```powershell
python agent_workflow.py
```

Prepare and run the local AI agent:

```powershell
ollama pull llama3.2:1b
python ollama_secure_agent.py
```

Ollama must be running locally with its API available at 127.0.0.1:11434.

Run the synthetic indirect prompt-injection experiment:

```powershell
python indirect_injection_test.py
```

All demonstration records are fictional.

## Security Principles Demonstrated

- Least privilege.
- Deny by default.
- Defense in depth.
- Record-level access control.
- Strict input validation.
- Independent tool authorization.
- Separation of trusted and untrusted data.
- Data exposure minimization.
- Security observability.
- Automated security regression testing.
- Reproducible evidence.

## Practical Security Relevance

This project explores defensive engineering concepts applicable to:

- AI-agent security.
- Secure application development.
- Tool execution security.
- Application authorization.
- Security monitoring.
- Detection engineering.
- Prompt-injection impact mitigation.

The project is a personal learning environment and portfolio demonstration, not evidence of production deployment experience.

## Development Milestones

| Milestone | Passing tests |
|---|---:|
| Initial authorization implementation | 8 |
| Local AI-agent validation | 13 |
| JSON and output hardening | 18 |
| Secure tool gateway | 30 |
| Security event logging | 39 |

Recent implementation commits:

- 6c5d963: Add secure tool gateway and operation validation.
- a352031: Add security event logging and authorization regression tests.

## Limitations

- Authentication uses a simulated fictional session.
- Session authenticity is not independently verified.
- Records are fictional and stored in memory.
- No production identity provider or database is integrated.
- Supported record owners are hardcoded.
- Tool results use string-based status handling.
- Exception messages may still expose untrusted content.
- Persistent structured audit logging is not implemented.
- Security event correlation is not implemented.
- No comprehensive prompt-injection benchmark has been performed.
- Production isolation, rate limiting, secrets management, and external integration security have not been established.
- Current tests do not demonstrate protection against all malicious inputs.

## Lessons Learned

An AI model's interpretation of a request must not independently authorize protected actions.

Authorization, input validation, and tool restrictions must be enforced by application-controlled security boundaries.

Successful prevention also does not eliminate the need for security monitoring.

Security events should provide useful evidence while minimizing the exposure of sensitive and untrusted data.

## Future Development

- Implement structured JSON security events.
- Introduce UTC timestamps and consistent event categories.
- Implement controlled persistent audit storage.
- Develop security event correlation and detection rules.
- Explore integration with the Sentinel training lab.
- Improve exception handling.
- Introduce structured tool-result types.
- Expand input-boundary and negative security tests.
- Develop more rigorous prompt-injection evaluation methods.
- Replace simulated authentication with independently verified identity controls.
- Assess authorized external integrations after appropriate safeguards are established.

## Project Direction

Continue developing this repository as a hands-on cybersecurity learning environment and a portfolio of verifiable defensive AI security engineering work.
