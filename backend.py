import logging
import re
import sqlite3
from pathlib import Path
from typing import NotRequired, TypedDict

from ai import AIResponse, AIServiceError, ask_ai
from db import (
    DATABASE_PATH,
    create_or_update_session,
    initialize_database,
    load_recent_messages,
    save_analysis as save_analysis_record,
    save_messages,
)


MAX_CODE_LENGTH = 8000
MAX_QUESTION_LENGTH = 1000
CHUNK_SIZE = 700
CHUNK_OVERLAP = 80
MAX_RETRIEVED_CHUNKS = 3
MAX_ANALYSIS_FIELD_LENGTHS = {
    "session_id": 128,
    "code": MAX_CODE_LENGTH,
    "summary": 1000,
    "explanation": 12000,
    "time_complexity": 2000,
    "space_complexity": 2000,
    "suggestions": 4000,
}
logger = logging.getLogger(__name__)
SAVE_ANALYSIS_FIELDS = (
    "session_id",
    "code",
    "summary",
    "explanation",
    "time_complexity",
    "space_complexity",
    "suggestions",
)
SAVE_REQUEST_PATTERNS = (
    r"^\s*(?:please\s+)?(?:save|store|bookmark)\b.*\b"
    r"(?:analysis|explanation|answer|result|summary)\b",
    r"^\s*(?:can|could|would)\s+you\s+(?:please\s+)?"
    r"(?:save|store|bookmark)\b.*\b"
    r"(?:analysis|explanation|answer|result|summary)\b",
    r"\b(?:i want|i would like|i'd like)\s+(?:you\s+to\s+|to\s+)?"
    r"(?:save|store|bookmark)\b.*\b"
    r"(?:analysis|explanation|answer|result|summary)\b",
    r"^\s*(?:please\s+)?(?:save|store|bookmark)\s+(?:it|this|that)\s*[.!?]*$",
    r"^\s*(?:can|could|would)\s+you\s+(?:please\s+)?"
    r"(?:save|store|bookmark)\s+(?:it|this|that)\s*[.!?]*$",
)
KNOWLEDGE_DIRECTORY = Path(__file__).with_name("docs") / "knowledge"
KNOWLEDGE_FILES = (
    ("Python Basics", "python_basics.md"),
    ("Data Structures and Algorithms", "dsa_basics.md"),
    ("Time and Space Complexity", "complexity_notes.md"),
    ("Sorting Algorithms", "sorting_algorithms.md"),
)
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "can", "do",
    "does", "for", "from", "how", "in", "is", "it", "of", "on", "or",
    "the", "this", "to", "using", "what", "when", "where", "which", "why",
    "with",
}


class AnalysisInputError(ValueError):
    """Raised when code analysis input is invalid."""


class AnalysisResult(TypedDict):
    answer: str
    analysis_id: NotRequired[str]
    save_error: NotRequired[str]
    summary: NotRequired[str]
    explanation: NotRequired[str]
    time_complexity: NotRequired[str]
    space_complexity: NotRequired[str]
    suggestions: NotRequired[list[str]]
    references: NotRequired[list[str]]


def _tokenize(text: str) -> list[str]:
    """Return lowercase search terms with common words removed."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    keywords = []
    for word in words:
        if word in STOP_WORDS or len(word) < 2:
            continue
        if word.endswith("ies") and len(word) > 4:
            word = word[:-3] + "y"
        elif word.endswith("s") and not word.endswith("ss") and len(word) > 3:
            word = word[:-1]
        keywords.append(word)
    return keywords


def _chunk_text(text: str) -> list[str]:
    """Split a note into word-aligned chunks with a small overlap."""
    text = " ".join(text.split())
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start:
                end = boundary

        chunks.append(text[start:end].strip())
        if end == len(text):
            break

        start = max(start + 1, end - CHUNK_OVERLAP)
        next_space = text.find(" ", start)
        if next_space != -1:
            start = next_space + 1

    return chunks


def _load_knowledge_chunks() -> list[dict[str, str]]:
    """Read the approved notes and attach source and chunk labels."""
    chunks = []
    for source, filename in KNOWLEDGE_FILES:
        note_path = KNOWLEDGE_DIRECTORY / filename
        note_text = note_path.read_text(encoding="utf-8")
        for chunk_number, text in enumerate(_chunk_text(note_text), start=1):
            chunks.append(
                {
                    "source": source,
                    "filename": filename,
                    "chunk": str(chunk_number),
                    "text": text,
                }
            )
    return chunks


KNOWLEDGE_CHUNKS = _load_knowledge_chunks()


def retrieve_learning_notes(query: str) -> list[dict[str, str]]:
    """Return up to three note chunks ranked by matching keywords."""
    query_terms = set(_tokenize(query))
    if not query_terms:
        return []

    scored_chunks = []
    for chunk in KNOWLEDGE_CHUNKS:
        chunk_terms = set(_tokenize(chunk["text"]))
        score = len(query_terms & chunk_terms)
        if score:
            scored_chunks.append((score, chunk))

    scored_chunks.sort(
        key=lambda item: (
            -item[0],
            item[1]["source"],
            int(item[1]["chunk"]),
        )
    )
    return [
        chunk
        for _, chunk in scored_chunks[:MAX_RETRIEVED_CHUNKS]
    ]


def _user_requested_save(question: str) -> bool:
    """Return true for a direct request to save the current analysis."""
    return any(
        re.search(pattern, question, re.IGNORECASE | re.DOTALL)
        for pattern in SAVE_REQUEST_PATTERNS
    )


def _failed_save_result() -> dict[str, object]:
    return {
        "success": False,
        "analysis_id": None,
        "message": "The analysis could not be saved.",
    }


def save_code_analysis(
    arguments: object,
    current_session_id: str,
    current_code: str,
    database_path: str | Path = DATABASE_PATH,
) -> dict[str, object]:
    """Validate a tool request and save it without trusting its session or code."""
    if not isinstance(arguments, dict) or set(arguments) != set(SAVE_ANALYSIS_FIELDS):
        return _failed_save_result()

    values: dict[str, str] = {}
    for field in SAVE_ANALYSIS_FIELDS:
        value = arguments.get(field)
        if (
            not isinstance(value, str)
            or not value.strip()
            or len(value) > MAX_ANALYSIS_FIELD_LENGTHS[field]
        ):
            return _failed_save_result()
        values[field] = value

    if (
        values["session_id"] != current_session_id
        or values["code"] != current_code
    ):
        return _failed_save_result()

    try:
        analysis_id = save_analysis_record(
            current_session_id,
            current_code,
            values["summary"].strip(),
            values["explanation"].strip(),
            values["time_complexity"].strip(),
            values["space_complexity"].strip(),
            values["suggestions"].strip(),
            database_path,
        )
    except sqlite3.Error as error:
        logger.error("Analysis save failed (%s).", type(error).__name__)
        return _failed_save_result()

    return {
        "success": True,
        "analysis_id": analysis_id,
        "message": "Analysis saved.",
    }


def analyze_code(
    code: str,
    question: str = "",
    session_id: str | None = None,
    *,
    structured_output: bool = False,
    allow_save_tool: bool = True,
) -> AnalysisResult:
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

    save_handler = None
    if allow_save_tool and _user_requested_save(question):
        if not session_id:
            raise AnalysisInputError(
                "A current session is required to save an analysis."
            )

        def handle_save(arguments: dict[str, object]) -> dict[str, object]:
            return save_code_analysis(arguments, session_id, code)

        save_handler = handle_save

    code_summary = " ".join(dict.fromkeys(_tokenize(code)[:40]))
    retrieval_query = f"{question.strip()}\n{code_summary}"
    references = retrieve_learning_notes(retrieval_query)
    ai_response: AIResponse = ask_ai(
        code,
        question.strip(),
        references,
        save_analysis_handler=save_handler,
        session_id=session_id if save_handler is not None else None,
        structured_output=structured_output,
    )

    result: AnalysisResult = {"answer": ai_response.answer}
    if structured_output:
        analysis = ai_response.structured_analysis
        if analysis is None:
            raise AIServiceError("Gemini did not return a structured analysis.")
        result["summary"] = analysis["summary"]
        result["explanation"] = analysis["explanation"]
        result["time_complexity"] = analysis["time_complexity"]
        result["space_complexity"] = analysis["space_complexity"]
        result["suggestions"] = analysis["suggestions"]
        result["references"] = list(
            dict.fromkeys(reference["filename"] for reference in references)
        )

    if ai_response.save_result is not None:
        if ai_response.save_result.get("success") is True:
            analysis_id = ai_response.save_result.get("analysis_id")
            if (
                not isinstance(analysis_id, int)
                or isinstance(analysis_id, bool)
                or analysis_id < 1
            ):
                raise AIServiceError("The save tool did not return a valid record ID.")
            result["analysis_id"] = str(analysis_id)
        else:
            save_message = ai_response.save_result.get("message")
            result["save_error"] = (
                save_message
                if isinstance(save_message, str)
                else "The analysis could not be saved."
            )
    return result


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
