import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "pharmaiq.db"

def connect():
    return sqlite3.connect(DB_PATH)

def initialize_database():
    with connect() as conn:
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
    with connect() as conn:
        conn.execute("""
            INSERT INTO batches VALUES (?, ?, ?, ?, ?)
        """, (batch_id, product, strength, analyst, str(date)))

def get_batches():
    with connect() as conn:
        return conn.execute(
            "SELECT batch_id FROM batches ORDER BY batch_id"
        ).fetchall()

def save_results(batch_id, results):
    with connect() as conn:
        conn.executemany("""
            INSERT INTO qc_results
            (batch_id, test_name, result, status)
            VALUES (?, ?, ?, ?)
        """, [
            (batch_id, name, value, status)
            for name, value, status in results
        ])

initialize_database()