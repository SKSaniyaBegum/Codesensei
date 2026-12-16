from pathlib import Path

from ai import ask_ai
from db import (
    DATABASE_PATH,
    create_or_update_session,
    initialize_database,
    load_recent_messages,
    save_messages,
)


MAX_CODE_LENGTH = 8000
MAX_QUESTION_LENGTH = 1000


class AnalysisInputError(ValueError):
    """Raised when code analysis input is invalid."""


def analyze_code(code: str, question: str = "") -> dict[str, str]:
    """Validate analysis input and return an AI-generated answer."""
    if not isinstance(code, str):
        raise AnalysisInputError("Code must be text.")
    if not code.strip():
        raise AnalysisInputError("Enter some code before requesting an analysis.")
    if len(code) > MAX_CODE_LENGTH:
        raise AnalysisInputError(
            f"Code must be {MAX_CODE_LENGTH} characters or fewer."
        )
    if not isinstance(question, str):
        raise AnalysisInputError("Question must be text.")
    if len(question) > MAX_QUESTION_LENGTH:
        raise AnalysisInputError(
            f"Question must be {MAX_QUESTION_LENGTH} characters or fewer."
        )

    answer = ask_ai(code, question.strip())
    return {"answer": answer}


def load_chat_history(
    session_id: str,
    database_path: str | Path = DATABASE_PATH,
) -> list[dict[str, str]]:
    """Initialize a session and return its recent conversation."""
    initialize_database(database_path)
    create_or_update_session(session_id, database_path)
    return load_recent_messages(session_id, database_path=database_path)


def save_chat_turn(
    session_id: str,
    user_message: str,
    assistant_message: str,
    database_path: str | Path = DATABASE_PATH,
) -> None:
    """Save both sides of a conversation turn together."""
    save_messages(
        session_id,
        [
            ("user", user_message),
            ("assistant", assistant_message),
        ],
        database_path,
    )
