# CodeSensei – Understand Any Code

CodeSensei is a workshop project that helps beginner programmers understand code. The planned app accepts code in any programming language and uses AI to explain it, estimate time and space complexity, and suggest improvements. The initial demo uses a sorting program.

The app does not run or compile pasted code. Explanations for languages other than Python are best-effort. The local reference notes focus on Python and Data Structures and Algorithms (DSA), so other language-specific answers may rely on general AI knowledge.

## Planned technology

- Python 3.11+
- Streamlit web interface (`app.py`)
- Shared analysis backend (`backend.py`)
- SQLite storage (`db.py`)
- Gemini through an OpenAI-compatible client (`ai.py`)
- Local keyword-search RAG over approved learning notes
- FastAPI service (`api.py`)
- GitHub and Streamlit Community Cloud

## Local setup

1. Install Python 3.11 or later and Git.
2. From the project folder, create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Copy `.env.example` to `.env` and add your own Gemini API key to `.env`. Never commit `.env` or share its contents.
4. Install dependencies from `requirements.txt` after that file is added with the team's approved dependencies. Do not install unapproved packages.
5. After the corresponding application files are implemented, start the web app with:

   ```powershell
   streamlit run app.py
   ```

6. To run the API locally after `api.py` is implemented and its approved dependencies are installed:

   ```powershell
   uvicorn api:app --reload
   ```

   The planned API routes are `GET /health` and `POST /analyze`.

The initial project setup does not yet include application code or a dependency manifest. The run commands above become usable as the matching build prompts add those files.

## Secrets and local data

- Use `.env` for local secrets and Streamlit Community Cloud secrets for deployment.
- `.env.example` contains placeholder text only.
- Local environment folders, SQLite database files, and deployment secrets are excluded from Git.
- Use only public, licensed, or team-authored sample learning documents. Do not paste passwords, API keys, personal information, or confidential code.

## Workshop delivery

The team plans to complete and deploy the MVP by Day 5. Day 6 is reserved for the demo and evaluation. See `docs/SRS.md` for the requirements, tests, architecture, and schedule, and `docs/BUILD_PROMPTS.md` for the step-by-step build sequence.
