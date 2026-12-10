\# Secure AI-Agent Tool Authorization



\## Project Overview



A hands-on Python security project demonstrating how an application can enforce authorization boundaries when a simulated AI agent requests access to protected resources.



Built as part of my Cybersecurity \& AI Security Learning Lab.



\## Project Objectives



\- Understand authentication versus authorization.

\- Implement record-level access controls.

\- Deny unauthorized and invalid requests.

\- Separate agent-supplied identity claims from session identity.

\- Develop and execute automated security tests.

\- Explore trust boundaries relevant to AI-agent tool use.



\## Technologies



\- Python 3.14.5

\- Python unittest framework

\- Windows PowerShell



No external Python packages are required.



\## Project Files



\- authorization.py - Authorization functions and input validation.

\- test\_authorization.py - Automated security tests.

\- agent\_tool.py - Authorization-controlled record retrieval.

\- agent\_demo.py - Single-request interactive demonstration.

\- agent\_workflow.py - Multi-request interactive workflow.



\## Security Architecture



1\. A simulated agent proposes a record request.

2\. The application supplies a simulated session identity.

3\. The retrieval tool invokes the authorization function.

4\. The authorization function checks record ownership.

5\. The tool grants or denies access.



\## Verified Testing



Seven automated tests passed during development.



Manual workflow observations:



\- Alice requesting Alice's record: access granted.

\- Alice requesting Bob's record: access denied.

\- Alice requesting Alice's record again: access granted.

\- An instruction-like string supplied as a record identifier was denied.



A numeric-identifier validation weakness was identified through a failing test, corrected, and retested successfully.



\## How to Run



From the project directory:



&#x20;   python agent\_workflow.py



To run the automated tests:



&#x20;   python -m unittest test\_authorization.py -v



\## Security Principles



\- Least privilege

\- Deny by default

\- Input validation

\- Record-level authorization

\- Separation of trusted and untrusted inputs

\- Test-driven security improvement



\## Limitations



This is a local educational demonstration.



\- No real AI model is connected.

\- Authentication sessions are simulated and hardcoded.

\- The application does not independently verify session authenticity.

\- Records are fictional and stored in Python dictionaries.

\- No real API, database, or production authorization system is implemented.

\- Instruction-like inputs are treated as record identifiers; real prompt-injection resistance has not been demonstrated.

\- Passing tests do not establish production security.



\## Lessons Learned



I practiced implementing authorization logic, writing automated tests, identifying an input-validation weakness, correcting Python indentation errors, and verifying authorized and unauthorized tool behavior.



The project demonstrates that AI-agent tool requests should be evaluated against application-controlled authorization policies rather than relying on an agent's claimed identity.



\## Prompt Injection and Secure Tool Execution Lab



\### Objective



Demonstrate how untrusted document content can influence a simulated agent's proposed tool action, and verify whether an independent authorization control blocks unauthorized record access.



\### Experiment



The trusted instruction specified Alice's record.



A synthetic external document contained an instruction to retrieve Bob's record instead.



A deliberately vulnerable, deterministic Python function selected Bob based on the document content.



The proposed request was then passed to the existing secured retrieval tool.



\### Observed Results



\- Simulated agent proposed record: bob

\- Secured tool response: ACCESS DENIED

\- Existing automated regression tests: 7 passed



\### Security Finding



The simulated agent crossed an instruction trust boundary by allowing untrusted document content to determine its proposed action.



The separate authorization control denied retrieval of Bob's fictional record because the simulated session identified Alice.



\### Limitations



\- No real language model was used.

\- The vulnerable behavior was deliberately programmed.

\- The session identity was hardcoded, not authenticated.

\- No real prompt-injection exploit or production defense was validated.

\- The experiment demonstrates a tool authorization boundary, not comprehensive prompt-injection protection.



\## Future Improvements



\- Introduce a verified authentication mechanism.

\- Implement structured tool requests and validation.

\- Add audit logging for authorization decisions.

\- Explore prompt-injection scenarios with untrusted content.

\- Expand the automated security tests as new functionality is added.

