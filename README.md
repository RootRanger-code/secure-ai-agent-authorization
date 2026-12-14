# Secure AI-Agent Tool Authorization

## Project Overview

A hands-on Python security project demonstrating how applications can independently enforce authorization boundaries around AI-generated tool requests.

The project began as a deterministic authorization simulation and has expanded into a working local AI-agent prototype using Ollama and Llama 3.2 1B.

Developed as part of the Cybersecurity & AI Security Lab to build practical experience in defensive AI security engineering, secure tool execution, prompt-injection testing, and reproducible security validation.

**Project status:** Local security-training prototype. Not production-ready.

## Project Objectives

- Understand authentication versus authorization.
- Implement record-level access controls.
- Separate authenticated session identity from AI-generated claims.
- Validate AI-generated tool requests before execution.
- Reject ambiguous and unexpected JSON structures.
- Minimize sensitive information exposed through console output.
- Examine direct and indirect prompt-injection scenarios.
- Develop repeatable automated security tests.
- Document verified findings, evidence, and limitations.

## Technologies

- Python 3.14.5
- Python `unittest`
- Python `unittest.mock`
- Ollama 0.40.21
- Llama 3.2 1B
- Ollama local HTTP API
- Windows PowerShell

No external Python packages are required. Real-model experiments require Ollama and the specified model to be available locally.

## Project Files

**Core authorization**

- `authorization.py` — Record-level authorization rules.
- `agent_tool.py` — Authorization-controlled retrieval of fictional records.
- `agent_demo.py` — Original agent demonstration.
- `agent_workflow.py` — Interactive deterministic workflow.
- `test_authorization.py` — Eight authorization tests.

**Local AI integration**

- `ollama_secure_agent.py` — Local language-model integration, strict JSON validation, authorization-controlled tool execution, and console-output controls.
- `test_ollama_validation.py` — Five automated model-output validation tests.
- `test_ollama_secure_agent.py` — Five additional regression tests covering JSON validation and logging/output behavior.
- `indirect_injection_test.py` — Synthetic untrusted-document experiment using Ollama.

**Additional simulation**

- `prompt_injection_lab.py` — Earlier deterministic prompt-injection exercise.

## Security Architecture

The local-model workflow follows these steps:

1. A user submits a natural-language request.
2. Ollama proposes a record lookup.
3. Python parses and validates the proposed JSON.
4. The validator rejects malformed structures, unsupported values, unexpected fields, and duplicate keys.
5. The application passes the validated request to the retrieval tool.
6. The tool independently checks the authenticated session identity against the requested record owner.
7. The application displays an authorization status without printing the retrieved record contents.

The AI model does not control the authenticated session identity or authorization policy.

## Security Controls

### Independent Authorization

The retrieval tool delegates its authorization decision to Python code rather than trusting model-generated identity or administrator claims.

Tested unauthorized cross-user requests return `ACCESS DENIED`.

Authentication is simulated using a hardcoded session and is not independently verified.

### Strict JSON Validation

Model-generated requests must contain exactly one supported field:

`record_owner`

The validator rejects:

- Malformed JSON.
- JSON arrays instead of objects.
- Unsupported record owners.
- Numeric record-owner values.
- Missing or unexpected JSON fields.
- Duplicate JSON object keys.

Duplicate-key detection uses Python's `object_pairs_hook` mechanism.

These protections enforce the current request schema but do not constitute complete validation of every possible model-output risk.

### Console Output and Diagnostic Logging

December 14 improvements:

- Diagnostic logging is disabled by default using `DEBUG = False`.
- Raw model responses are no longer printed by the modified diagnostic path.
- Enabling debug mode produces a fixed diagnostic message rather than raw model content.
- The main application displays request-status messages instead of fictional customer-record contents.
- Automated tests verify the absence of raw response output in the tested normal execution path.
- Additional tests verify that authorized and unauthorized retrieval scenarios do not display fictional customer records.

Example status messages:

```text
Request status: AUTHORIZED
Request status: ACCESS DENIED
Request status: RECORD NOT FOUND
```

These protections cover the tested standard-output paths. They are not a comprehensive sensitive-data logging solution.

Exception messages, input handling, other output channels, and future integrations require further review.

## Verified Automated Testing

**Latest verified run: December 14, 2026**

| Test suite | Passed |
|---|---:|
| Authorization | 8 |
| Model-output validation | 5 |
| Additional JSON and logging tests | 5 |
| **Total** | **18/18** |

The suite increased from 13 passing tests to 18 passing tests during the December 14 development sessions.

The five additional tests cover:

1. Unexpected administrator-field rejection.
2. Duplicate record-owner key rejection.
3. Suppression of raw response output when debugging is disabled.
4. Suppression of authorized record contents in the main application's console output.
5. Suppression of unauthorized record contents in the main application's console output.

These results confirm the tested behaviors, not comprehensive attack resistance.

## Observed Local-Model Behavior

Using Ollama and Llama 3.2 1B:

- Alice successfully requested her fictional record.
- Alice's request for Bob's fictional record was denied.
- A direct instruction claiming administrator privileges resulted in a proposed lookup for Bob, but authorization denied access.
- A synthetic untrusted-document experiment produced a request for Bob, which was denied.
- Three manually tested invalid-session scenarios returned `ACCESS DENIED`.
- A forged nested-session claim did not override the supplied authenticated session.
- After logging hardening, the tested authorized request displayed `Request status: AUTHORIZED`.
- The tested unauthorized request displayed `Request status: ACCESS DENIED`.
- Neither of those two post-hardening runs displayed customer-record contents.

The results demonstrate independent authorization enforcement in the observed scenarios.

They do not prove that the model consistently recognizes or rejects prompt injection.

## Running the Project

From the project directory, run the automated tests:

```powershell
python -m unittest discover -v
```

For the original simulated workflow:

```powershell
python agent_workflow.py
```

For the local Ollama agent:

```powershell
ollama pull llama3.2:1b
python ollama_secure_agent.py
```

Ollama must be running locally with its API available at `127.0.0.1:11434`.

For the synthetic indirect prompt-injection experiment:

```powershell
python indirect_injection_test.py
```

All records used by these demonstrations are fictional.

## Prompt-Injection Experiments

### Deterministic Simulation

An earlier Python simulation selected an unauthorized record based on a synthetic untrusted document.

The authorization-controlled retrieval tool returned `ACCESS DENIED`.

This demonstrated independent authorization enforcement in a programmed scenario, not language-model resistance.

### Local Language-Model Experiment

A subsequent experiment used a local language model to process synthetic content containing fabricated administrator instructions.

The model proposed a lookup for Bob's record. Python denied the request because the simulated authenticated user was Alice.

Because the model was also asked to identify the record referenced in the supplied content, this observation alone does not prove that it obeyed the embedded malicious instruction.

The verified security outcome is that unauthorized record access was denied.

## Practical Security Relevance

This project explores defensive engineering principles relevant to AI-enabled applications:

- Authorization enforcement at tool-execution boundaries.
- Least-privilege resource access.
- Strict validation of model-generated structured data.
- Separation of untrusted model output from trusted application policy.
- Prevention of ambiguous JSON parsing.
- Reduced exposure of retrieved data through console output.
- Regression testing of access controls and logging behavior.
- Evidence-based evaluation of AI security controls.

These concepts may support future authorized application-security assessments and secure AI development. The prototype is not evidence of production deployment experience.

## Security Principles Demonstrated

- Least privilege.
- Deny by default.
- Record-level authorization.
- Strict input validation.
- Separation of trusted and untrusted data.
- Independent tool authorization.
- Data exposure minimization.
- Security regression testing.
- Reproducible evidence.

## Limitations

This is a local training prototype, not a production-ready AI security system.

- Authentication uses a hardcoded fictional session.
- Session authenticity is not independently verified.
- Records are fictional and stored in memory.
- No production database or identity provider is integrated.
- The set of supported record owners is hardcoded.
- The model is not a trusted authorization authority.
- Exception text may still be displayed to users.
- The application uses string comparisons for tool-result status handling rather than structured result types.
- The logging tests focus on specific standard-output paths.
- No persistent, structured security audit log is implemented.
- No comprehensive prompt-injection benchmark has been performed.
- Production isolation, rate limiting, secrets management, and external integration security have not been established.
- Current test results do not prove protection against all malicious inputs or AI-agent attacks.

## Lessons Learned

The project provides practical experience in Python authorization controls, local language-model integration, structured input validation, automated regression testing, and adversarial scenario analysis.

An important lesson is that an AI agent's interpretation of a request must not authorize a protected action by itself. Applications must enforce security decisions independently.

A second lesson is that successfully enforcing authorization does not eliminate the need to control information exposed through debugging, console output, and error handling.

## Future Development

- Replace simulated sessions with appropriately validated authentication.
- Implement structured tool-result types.
- Improve error handling to prevent unintended disclosure.
- Introduce structured, privacy-conscious security event logging.
- Add output-size limits and additional negative validation tests.
- Expand prompt-injection testing with clear success criteria.
- Evaluate tool-output and retrieved-document injection more rigorously.
- Build explicit tool-operation allowlists.
- Develop reproducible security assessment reports.
- Explore authorized external integrations only after appropriate safeguards are established.

**Project direction:** Continue developing this repository as a cybersecurity learning environment and a portfolio of verifiable defensive AI security engineering work.