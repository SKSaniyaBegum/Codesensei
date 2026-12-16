from contextlib import closing
from datetime import datetime, timezone
import sqlite3
from pathlib import Path
from typing import Literal


DATABASE_PATH = Path(__file__).with_name("codesensei.db")
MessageRole = Literal["user", "assistant"]


def get_connection(database_path: str | Path = DATABASE_PATH) -> sqlite3.Connection:
    """Open a database connection with foreign-key checks enabled."""
    connection = sqlite3.connect(database_path)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database_path: str | Path = DATABASE_PATH) -> None:
    """Create the CodeSensei tables and indexes if they do not exist."""
    connection = get_connection(database_path)
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                last_active_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
                message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS analyses (
                analysis_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                code TEXT NOT NULL,
                summary TEXT NOT NULL,
                explanation TEXT NOT NULL,
                time_complexity TEXT NOT NULL,
                space_complexity TEXT NOT NULL,
                suggestions TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
                    ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_messages_session_created
                ON messages(session_id, created_at);

            CREATE INDEX IF NOT EXISTS idx_analyses_session_created
                ON analyses(session_id, created_at);
            """
        )
    finally:
        connection.close()


def create_or_update_session(
    session_id: str,
    database_path: str | Path = DATABASE_PATH,
) -> None:
    """Create a session or update its last-active timestamp."""
    timestamp = datetime.now(timezone.utc).isoformat()
    with closing(get_connection(database_path)) as connection:
        connection.execute(
            """
            INSERT INTO sessions (session_id, created_at, last_active_at)
            VALUES (?, ?, ?)
            ON CONFLICT(session_id) DO UPDATE
            SET last_active_at = excluded.last_active_at
            """,
            (session_id, timestamp, timestamp),
        )
        connection.commit()


def save_messages(
    session_id: str,
    messages: list[tuple[MessageRole, str]],
    database_path: str | Path = DATABASE_PATH,
) -> None:
    """Save a group of messages in one database transaction."""
    timestamp = datetime.now(timezone.utc).isoformat()
    rows = [
        (session_id, role, content, timestamp)
        for role, content in messages
    ]
    with closing(get_connection(database_path)) as connection:
        connection.executemany(
            """
            INSERT INTO messages (session_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
            """,
            rows,
        )
        connection.commit()


def load_recent_messages(
    session_id: str,
    limit: int = 50,
    database_path: str | Path = DATABASE_PATH,
) -> list[dict[str, str]]:
    """Return the newest messages in chronological order."""
    if limit < 1:
        raise ValueError("Message limit must be at least 1.")

    with closing(get_connection(database_path)) as connection:
        rows = connection.execute(
            """
            SELECT role, content
            FROM messages
            WHERE session_id = ?
            ORDER BY message_id DESC
            LIMIT ?
            """,
            (session_id, limit),
        ).fetchall()

    return [
        {"role": role, "content": content}
        for role, content in reversed(rows)
    ]


def save_analysis(
    session_id: str,
    code: str,
    summary: str,
    explanation: str,
    time_complexity: str,
    space_complexity: str,
    suggestions: str,
    database_path: str | Path = DATABASE_PATH,
) -> int:
    """Insert a completed analysis and return its committed record ID."""
    timestamp = datetime.now(timezone.utc).isoformat()
    with closing(get_connection(database_path)) as connection:
        cursor = connection.execute(
            """
            INSERT INTO analyses (
                session_id,
                code,
                summary,
                explanation,
                time_complexity,
                space_complexity,
                suggestions,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                code,
                summary,
                explanation,
                time_complexity,
                space_complexity,
                suggestions,
                timestamp,
            ),
        )
        analysis_id = cursor.lastrowid
        if analysis_id is None:
            raise sqlite3.DatabaseError("SQLite did not return an analysis ID.")
        connection.commit()
    return analysis_id
