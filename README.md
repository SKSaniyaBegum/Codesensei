# CodeSensei - Understand Any Code

CodeSensei is an educational app for beginner and intermediate programmers. It accepts a short code sample and uses Gemini to explain it, estimate time and auxiliary-space complexity, and suggest improvements. The app does not execute or compile submitted code.

## Features

- Streamlit interface with a loadable bubble-sort sample.
- Plain-English summaries and explanations, complexity estimates, and suggestions.
- Keyword retrieval over four team-authored Python and DSA learning notes, with source filenames in the results.
- SQLite chat history and an allowlisted `save_code_analysis` tool for explicitly requested saved analyses.
- FastAPI `GET /health` and `POST /analyze` endpoints that reuse the shared backend.

## Requirements

- Python 3.11 or newer
- Git
- Internet access for Gemini-powered analysis

Install the project's dependencies from `requirements.txt`; no separate package installation is needed for either app.

## Local setup

Run these commands from the repository folder.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -m pip install -r requirements.txt
```

Edit `.env` and replace the placeholder value:

```text
GEMINI_API_KEY=replace_with_your_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

`GEMINI_API_KEY` is required. `GEMINI_MODEL` is optional and defaults to `gemini-3.5-flash-lite`. The app checks process environment variables first, then `.env`, then Streamlit secrets. Never commit `.env` or paste a real key into source code, issues, screenshots, or chat.

### macOS or Linux

```sh
python3 -m venv .venv
source .venv/bin/activate
cp .env.example .env
python -m pip install -r requirements.txt
```

## Run the Streamlit app

With the virtual environment active:

```sh
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. Select **Load sample sorting program**, then **Analyze code** to try the included example. Submitted code is sent for explanation only; it is never run by CodeSensei.

## Run the FastAPI service

In another terminal with the same virtual environment active:

```sh
python -m uvicorn api:app --reload
```

The API is intended for local demonstration. Check its health endpoint:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health"
```

Expected response:

```json
{
  "status": "ok",
  "service": "CodeSensei API"
}
```

Send an analysis request from PowerShell:

```powershell
$body = @{
    session_id = "demo-session-001"
    code = "print(1)"
    question = "Explain this code."
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/analyze" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

The request requires `session_id` and non-empty `code`; `question` is optional. Code is limited to 8,000 characters, the session ID to 128 characters, and the question to 1,000 characters. A successful response contains `success`, `summary`, `explanation`, `time_complexity`, `space_complexity`, `suggestions`, and retrieved `references`. Invalid requests return 422; unavailable AI configuration or provider service returns 503.

Stop either local server with **Ctrl+C**.

## Storage and local data

SQLite stores chat messages and analyses in `codesensei.db` beside the application files. The database is created locally and is excluded from Git. It is suitable for the workshop demo; do not rely on the local database file as durable production storage.

## Deploy the Streamlit app

The supported deployment target is the Streamlit app; the FastAPI service is for local demonstration unless a separate API host is configured.

1. Push the project to a GitHub repository.
2. In [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud), create an app connected to that repository and select `app.py` as the entry point.
3. In the app's settings, add the following under **Secrets**, using your own Gemini key:

   ```toml
   GEMINI_API_KEY = "your-gemini-api-key"
   GEMINI_MODEL = "gemini-3.5-flash-lite"
   ```

4. Deploy the app and verify that it opens, loads the sample, and completes an analysis. Do not commit the secrets file or include its contents in screenshots.

No live deployment URL is recorded here because one has not been verified for this repository. Deployment instructions do not imply that the app is deployed.

## Limitations and safety

- Answers and complexity estimates are best-effort and may be incorrect; review them before relying on them.
- The bundled references focus on Python and data structures and algorithms. Other languages may be explained from general model knowledge.
- The app does not execute or compile code and is not a security scanner.
- The workshop MVP has no user accounts or authentication. Do not submit passwords, API keys, personal information, or confidential code.
- SQLite storage is intended for the local demo and may not persist across hosted-app restarts or redeployments.

See [docs/SRS.md](docs/SRS.md) for requirements and architecture, and [docs/BUILD_PROMPTS.md](docs/BUILD_PROMPTS.md) for the workshop build sequence.
