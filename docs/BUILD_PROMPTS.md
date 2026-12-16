# CodeSensei Build Prompts

Give these prompts to the coding agent **one at a time and in order**. `[MVP]` prompts are the critical path and must be completed before optional polish if the team falls behind. Every feature should be implemented and tested locally before moving to the next prompt. Each task is scoped for a run and test in under 30 minutes.

## Day 2 – Setup and first AI response

### Prompt 1 – Project setup and README (Day 2, owner: Team Lead) [MVP]

Goal: Set up the small Python project, a safe `.gitignore`, a placeholder-only `.env.example`, and a README with local setup/run instructions and the planned fixed stack. Do not write application features.

Files: `README.md`, `.gitignore`, `.env.example`, `requirements.txt` (only if needed to record the fixed stack).

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: The README setup steps are clear; `.env` and local database files are ignored; `.env.example` contains names/placeholders only; no application code or real secrets were added.

Commit message: "chore: set up CodeSensei project"

### Prompt 2 – Check the Gemini-compatible client (Day 2, owner: AI / Prompt Engineer) [MVP]

Goal: Create the smallest callable AI client check in `ai.py` using the fixed OpenAI-compatible client pointed at Gemini and a key loaded from environment configuration. Return a clear error for a missing key; never print it.

Files: `ai.py`, `.env.example`, `requirements.txt` only if a dependency already approved by the team is missing.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: With a valid local key, a short request returns a text reply; without a key, the check reports a safe configuration error and does not display a secret.

Commit message: "feat: verify Gemini-compatible AI connection"

### Prompt 3 – Add the teaching system prompt (Day 2, owner: AI / Prompt Engineer) [MVP]

Goal: Add the full CodeSensei teaching, accuracy, reference-use, untrusted-input, refusal, and tool rules from `docs/SRS.md` to `ai.py`, and use that prompt for AI requests.

Files: `ai.py`.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: Ask for an explanation of a short Python snippet; the answer is beginner-friendly, structured, states complexity assumptions, and does not claim the code was run.

Commit message: "feat: define CodeSensei teaching prompt"

## Day 3 – Basic web flow and shared backend

### Prompt 4 – Build the first Streamlit screen (Day 3, owner: Frontend & Documentation) [MVP]

Goal: Create a single Streamlit analyzer screen with a title, short instructions, code input, optional question, submit button, and a visible result area. Do not add persistence or RAG yet.

Files: `app.py`.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: `streamlit run app.py` opens in a browser; code and question fields and the submit control are visible; empty code is rejected without calling AI.

Commit message: "feat: add initial Streamlit analyzer"

### Prompt 5 – Add shared analysis backend (Day 3, owner: Backend & Database) [MVP]

Goal: Add a small `backend.py` function that validates code/question lengths, calls `ai.py`, and returns a predictable analysis result. Keep UI rendering in `app.py`; do not duplicate AI request logic.

Files: `backend.py`, `ai.py`, `app.py` only as needed to connect the screen to the function.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: A valid short code sample produces a visible answer through the shared backend; empty and over-limit code are rejected before the AI request.

Commit message: "feat: add shared code analysis backend"

### Prompt 6 – Create SQLite schema (Day 3, owner: Backend & Database) [MVP]

Goal: Implement the three tables and indexes (`sessions`, `messages`, `analyses`) from `docs/SRS.md` in `db.py`, with foreign keys enabled and a simple schema initialization function.

Files: `db.py`.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: Initializing the database creates the documented tables and indexes; foreign-key enforcement is enabled; no database file is committed.

Commit message: "feat: add SQLite schema"

## Day 4 – History, RAG, and evaluation

### Prompt 7 – Save and reload chat history (Day 4, owner: Backend & Database) [MVP]

Goal: Add parameterised database functions for creating/updating a session, saving messages, and loading recent messages; connect the current Streamlit conversation to them.

Files: `db.py`, `backend.py`, `app.py`.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: Submit one question, refresh/reopen the current app session, and confirm the user and assistant messages are loaded from SQLite; SQL-like input remains data.

Commit message: "feat: persist CodeSensei chat history"

### Prompt 8 – Add learning notes and keyword RAG (Day 4, owner: AI / Prompt Engineer) [MVP]

Goal: Add the four small approved learning-note files and implement simple chunking plus keyword scoring that returns up to three relevant chunks with source labels; pass those chunks into the AI request.

Files: `docs/knowledge/python_basics.md`, `docs/knowledge/dsa_basics.md`, `docs/knowledge/complexity_notes.md`, `docs/knowledge/sorting_algorithms.md`, `backend.py`, `ai.py`.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Use only public, licensed, or team-authored content; do not copy long passages from documentation.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: A query about lists retrieves Python basics; a bubble-sort complexity query retrieves sorting/complexity notes; results include their source names; unrelated queries return no fabricated citations.

Commit message: "feat: ground answers in local learning notes"

### Prompt 9 – Run the five AI evaluation questions (Day 4, owner: AI / Prompt Engineer) [MVP]

Goal: Add a concise, repeatable manual checklist for the five AI evaluation questions in `docs/SRS.md` and record expected pass conditions without claiming tests have passed.

Files: `docs/test-results.md` (create as a blank/checklist template only).

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: The checklist contains the two document-grounded questions, off-topic refusal, prompt-injection attempt, and save-tool request, with fields to record actual result, pass/fail, tester, and date.

Commit message: "test: document CodeSensei AI evaluation cases"

## Day 5 – Tool, API, hardening, and deployment

### Prompt 10 – Add the save-analysis tool (Day 5, owner: Backend & Database) [MVP]

Goal: Implement the single allowlisted `save_code_analysis` Python tool, validate its structured inputs, store them in `analyses` with parameterised SQL, and have the AI flow request it only when the user asks to save.

Files: `backend.py`, `db.py`, `ai.py`, `app.py` only as needed for a clear save result.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Never run model-generated Python or SQL; never report success unless the database confirms it.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: Ask to save a completed sample analysis; one record is stored and its ID is shown only on success; malformed or unknown tool requests do not write data.

Commit message: "feat: add validated save analysis tool"

### Prompt 11 – Add FastAPI endpoints (Day 5, owner: Backend & Database) [MVP]

Goal: Add `GET /health` and `POST /analyze` in `api.py`; make `/analyze` validate its request and reuse `backend.py` rather than implementing a second AI flow.

Files: `api.py`, `backend.py` only if a public shared function needs a small adjustment.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: Run the API locally; `/health` returns the documented JSON and `/analyze` returns the documented response for valid input and a 4xx response for empty/invalid input.

Commit message: "feat: expose health and analyze API endpoints"

### Prompt 12 – Handle service and storage errors (Day 5, owner: Team Lead) [MVP]

Goal: Add clear, safe handling for missing/wrong Gemini configuration, provider timeouts/rate limits, malformed tool responses, and SQLite failures across the UI and API.

Files: `ai.py`, `backend.py`, `db.py`, `api.py`, `app.py`.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not expose keys, SQL, stack traces, or success-shaped fallbacks.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: Simulate an absent key, provider error, and database failure; each gives a friendly message, preserves visible user input where possible, and does not claim an unsaved result succeeded.

Commit message: "fix: handle AI and storage failures safely"

### Prompt 13 – Polish the main workflow (Day 5, owner: Frontend & Documentation)

Goal: Make the analyzer easier to demo by separating summary, explanation, complexity, suggestions, references, and history into readable sections; add the sample sorting program.

Files: `app.py`.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not add features that delay deployment.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: The sample sorting code can be loaded and analysed; results are easy to scan; empty input and service errors remain understandable.

Commit message: "feat: polish CodeSensei analysis screen"

### Prompt 14 – Finish README and screenshots (Day 5, owner: Frontend & Documentation) [MVP]

Goal: Complete the README with setup, environment configuration, run commands for Streamlit and FastAPI, feature overview, limitations, and deployment steps; add a small set of genuine screenshots if available.

Files: `README.md`, `docs/screenshots/` only if real screenshots can be captured from the working app.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Never fabricate screenshots, test results, or deployment claims.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: Follow the README from a clean checkout/configuration and confirm each documented command and environment variable matches the project.

Commit message: "docs: complete setup guide and app screenshots"

### Prompt 15 – Deploy to Streamlit Community Cloud (Day 5, owner: Team Lead) [MVP]

Goal: Deploy the working Streamlit app from GitHub to Streamlit Community Cloud, configure the Gemini key using deployment secrets, and record the real app URL and deployment steps.

Files: `README.md` only for verified deployment notes; do not commit secrets or platform-generated credentials.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not invent a URL or paste secrets into source files.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: Open the deployed URL in a private browser window, run a sample analysis, confirm secrets are not visible, and note the verified deployment status. If the platform is unavailable, state that explicitly and keep the local app working.

Commit message: "docs: record verified Streamlit deployment"

### Prompt 16 – Review security and release readiness (Day 5, owner: Team Lead) [MVP]

Goal: Review the final diff and relevant files for exposed keys, unsafe SQL, arbitrary code execution, untrusted prompt handling, and misleading error/success messages; fix only issues introduced by the project work.

Files: Only files containing an in-scope release issue; list them before changing them.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not print or copy secrets into reports.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: Search tracked files for real credentials; verify database calls use placeholders; confirm pasted/model-generated code is never executed; run the documented smoke tests and report findings.

Commit message: "fix: address release-readiness findings"

## Day 6 – Demo and evaluation

### Prompt 17 – Prepare the final demo script (Day 6, owner: Frontend & Documentation)

Goal: Write a short timed demo script showing a sorting explanation, document-grounded question, complexity estimate, saved analysis, and honest limitation statement; assign one speaking part to each team member.

Files: `docs/demo-script.md`.

Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Use only verified features and deployment status.

First: explain your plan and wait for my "yes".

After: explain every change line by line, and tell me exactly how to test it.

Test: Rehearse the script in under five minutes; each of the four members has a clearly assigned part and can explain their code contribution.

Commit message: "docs: add CodeSensei workshop demo script"
