import re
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
CHUNK_SIZE = 700
CHUNK_OVERLAP = 80
MAX_RETRIEVED_CHUNKS = 3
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

    code_summary = " ".join(dict.fromkeys(_tokenize(code)[:40]))
    retrieval_query = f"{question.strip()}\n{code_summary}"
    references = retrieve_learning_notes(retrieval_query)
    answer = ask_ai(code, question.strip(), references)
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
