import sqlite3
from contextlib import contextmanager

DB_PATH = "todos.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


@contextmanager
def get_db():
    conn = _connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                title        TEXT    NOT NULL,
                description  TEXT,
                status       TEXT    NOT NULL DEFAULT 'pending',
                created_at   TEXT    NOT NULL,
                updated_at   TEXT    NOT NULL,
                completed_at TEXT
            )
        """)
        existing = {row[1] for row in conn.execute("PRAGMA table_info(todos)")}
        if "completed_at" not in existing:
            conn.execute("ALTER TABLE todos ADD COLUMN completed_at TEXT")
