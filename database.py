import sqlite3
from contextvars import ContextVar
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).parent / "pharmaiq.db"

_workspace_db = ContextVar("workspace_db", default=None)

def set_workspace(path):
    """Bind this Streamlit script thread to its own database."""
    return _workspace_db.set(Path(path))

def reset_workspace(token):
    _workspace_db.reset(token)

def connect():
    conn = sqlite3.connect(_workspace_db.get() or DB_PATH, timeout=5)
    conn.execute("PRAGMA busy_timeout=5000")
    return conn

def initialize_database():
    with closing(connect()) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS batches (
                batch_id TEXT PRIMARY KEY,
                product TEXT NOT NULL,
                strength TEXT NOT NULL,
                analyst TEXT NOT NULL,
                manufacturing_date TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS qc_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                batch_id TEXT NOT NULL,
                test_name TEXT NOT NULL,
                result REAL NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

def register_batch(batch_id, product, strength, analyst, date):
    with closing(connect()) as conn, conn:
        conn.execute("""
            INSERT INTO batches VALUES (?, ?, ?, ?, ?)
        """, (batch_id, product, strength, analyst, str(date)))

def get_batches():
    with closing(connect()) as conn, conn:
        return conn.execute(
            "SELECT batch_id FROM batches ORDER BY batch_id"
        ).fetchall()

def save_results(batch_id, results):
    with closing(connect()) as conn, conn:
        conn.executemany("""
            INSERT INTO qc_results
            (batch_id, test_name, result, status)
            VALUES (?, ?, ?, ?)
        """, [
            (batch_id, name, value, status)
            for name, value, status in results
        ])

