from database import connect
from contextlib import closing


def initialize_qms():
    with closing(connect()) as conn, conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS investigations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                qc_result_id INTEGER UNIQUE NOT NULL,
                batch_id TEXT NOT NULL,
                investigator TEXT NOT NULL,
                observation TEXT NOT NULL,
                status TEXT DEFAULT 'Open',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS capa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                investigation_id INTEGER NOT NULL,
                corrective_action TEXT NOT NULL,
                preventive_action TEXT NOT NULL,
                responsible_person TEXT NOT NULL,
                due_date TEXT NOT NULL,
                status TEXT DEFAULT 'Open'
            );

            CREATE TABLE IF NOT EXISTS risk_assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                batch_id TEXT NOT NULL,
                hazard TEXT NOT NULL,
                severity INTEGER NOT NULL,
                occurrence INTEGER NOT NULL,
                detectability INTEGER NOT NULL,
                rpn INTEGER NOT NULL,
                risk_level TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS audit_trail (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_name TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT NOT NULL,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP
            );
        """)


def calculate_risk(severity, occurrence, detectability):
    rpn = severity * occurrence * detectability

    if rpn >= 60:
        level = "High"
    elif rpn >= 20:
        level = "Medium"
    else:
        level = "Low"

    return rpn, level


