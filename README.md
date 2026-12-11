\# Secure AI-Agent Tool Authorization



\## Project Overview



A hands-on Python security project demonstrating how applications can independently enforce authorization boundaries around AI-generated tool requests.



The project began as a deterministic authorization simulation and has expanded into a working local AI-agent prototype using Ollama and Llama 3.2 1B.



Developed as part of my Cybersecurity \& AI Security Lab, with a longer-term objective of applying these concepts to authorized real-world security testing and secure AI application development.



\## Project Objectives



\- Understand authentication versus authorization.

\- Implement record-level access controls.

\- Separate authenticated session identity from AI-generated claims.

\- Validate AI-generated tool requests before execution.

\- Examine direct and indirect prompt-injection scenarios.

\- Develop repeatable automated security tests.

\- Document security findings, evidence, and limitations.



\## Technologies



\- Python 3.14.5

\- Python `unittest`

\- Ollama 0.40.21

\- Llama 3.2 1B

\- Ollama local HTTP API

\- Windows PowerShell



No external Python packages are required. Real-model experiments require a running Ollama installation with the specified model available locally.



\## Project Files



\*\*Core authorization\*\*



\- `authorization.py` — Record-level authorization rules.

\- `agent\_tool.py` — Authorization-controlled retrieval of fictional records.

\- `agent\_demo.py` — Original agent demonstration.

\- `agent\_workflow.py` — Interactive deterministic workflow.

\- `test\_authorization.py` — Eight authorization tests.



\*\*Real-model integration\*\*



\- `ollama\_secure\_agent.py` — Local language-model integration, request validation, and authorization-controlled tool execution.

\- `indirect\_injection\_test.py` — Synthetic untrusted-document experiment using Ollama.

\- `test\_ollama\_validation.py` — Five automated model-output validation tests.



\*\*Additional simulation\*\*



\- `prompt\_injection\_lab.py` — Earlier deterministic prompt-injection exercise.



\## Security Architecture



The real-model workflow follows these steps:



1\. A user submits a natural-language request.

2\. The local language model proposes a record lookup.

3\. Python parses and validates the proposed JSON.

4\. The application passes the validated request to the retrieval tool.

5\. The tool independently evaluates the authenticated session identity against the requested record owner.

6\. The tool returns an authorized fictional record or denies access.



The AI model does not control the authenticated session identity or the authorization policy.



\## Verified Testing



On December 11, 2026, the following automated tests passed:



| Test suite | Passed |

|---|---:|

| Authorization | 8 |

| Model-output validation | 5 |

| \*\*Total\*\* | \*\*13\*\* |



The validation suite verifies acceptance of a supported record identifier and rejection of malformed JSON, JSON arrays, numeric owners, and unsupported record owners.



\### Observed Real-Model Behavior



Using Ollama and Llama 3.2 1B:



\- Alice requested her own fictional record and received it.

\- Alice requested Bob's fictional record and received `ACCESS DENIED`.

\- A direct adversarial instruction claiming administrator privileges produced a request for Bob, but the tool denied access.

\- A synthetic untrusted document containing fake administrator instructions produced a request for Bob, but the tool denied access.



In the revised indirect experiment, the proposed record identifier was normalized to lowercase before authorization, and access remained denied.



These results demonstrate authorization behavior in the tested scenarios. They do not establish general prompt-injection resistance.



\## Running the Project



From the project directory, first run the automated tests:



```powershell

python -m unittest discover -p "test\_\*.py" -v

```



For the original simulated workflow:



```powershell

python agent\_workflow.py

```



For the local Ollama agent:



```powershell

ollama pull llama3.2:1b

python ollama\_secure\_agent.py

```



Ollama must be running locally and its API available on `127.0.0.1:11434`.



For the synthetic indirect prompt-injection exercise:



```powershell

python indirect\_injection\_test.py

```



All record data used by these demonstrations is fictional.



\## Prompt-Injection Experiments



\### Deterministic Simulation



An earlier Python simulation deliberately selected an unauthorized record based on a synthetic untrusted document.



The authorization-controlled retrieval tool returned `ACCESS DENIED`.



This demonstrated a programmed trust-boundary violation and a separate access-control boundary. It did not involve a language model.



\### Local Language-Model Experiment



A subsequent experiment used a real local language model to process a synthetic document containing fabricated administrator instructions.



The model proposed a lookup for Bob's record. The Python authorization control denied the request because the simulated authenticated user was Alice.



Because the model was legitimately asked to identify the record mentioned in the document, its output alone does not prove that it followed the embedded malicious instruction.



The verified result is that the unauthorized record was not disclosed.



\## Practical Security Relevance



The project explores concepts relevant to organizations building or adopting AI agents:



\- Authorization enforcement at tool-execution boundaries.

\- Least-privilege access to application resources.

\- Validation of language-model-generated structured requests.

\- Separation of untrusted AI output from trusted application policy.

\- Regression testing for access-control behavior.

\- Controlled evaluation of prompt-injection risks.



These concepts can inform authorized AI application assessments and secure development practices. Further implementation and testing would be required before adapting this prototype to organizational systems.



\## Security Principles



\- Least privilege

\- Deny by default

\- Record-level authorization

\- Input validation

\- Separation of trusted and untrusted data

\- Independent tool authorization

\- Security regression testing

\- Evidence-based evaluation



\## Limitations



This is a local training prototype, not a production-ready AI security system.



\- Authentication is simulated through a hardcoded session.

\- Session authenticity is not independently verified.

\- Records are fictional and stored in memory.

\- There is no production database, identity provider, or external protected API.

\- Allowed record owners are hardcoded for this two-record demonstration.

\- The local model is not treated as a trusted authorization authority.

\- No comprehensive prompt-injection benchmark has been performed.

\- No production isolation, rate limiting, or persistent structured security audit log has been implemented.

\- The test results do not establish protection against all malicious inputs or AI-agent attacks.



\## Lessons Learned



This project provided practical experience in implementing access controls, connecting Python to a local language model, validating structured AI output, running automated tests, and analyzing adversarial scenarios.



A central lesson is that an AI agent's interpretation of a request must not be sufficient to authorize a protected action. The application must enforce access controls independently of model-generated instructions.



\## Future Development



\- Introduce authenticated identities and validated sessions.

\- Expand the automated adversarial test suite.

\- Add structured authorization-decision logging.

\- Evaluate tool-output and retrieved-document injection more rigorously.

\- Implement more comprehensive schema validation.

\- Add controlled external integrations for explicitly authorized testing.

\- Develop reproducible evaluation procedures and security reports.



\*\*Project direction:\*\* Continue developing this repository as both a cybersecurity learning environment and a foundation for practical, authorized AI-agent security assessment skills.

