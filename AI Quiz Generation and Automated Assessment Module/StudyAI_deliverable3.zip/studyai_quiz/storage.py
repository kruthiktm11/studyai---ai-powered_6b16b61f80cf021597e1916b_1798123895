import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent.parent / "studyai_attempts.db"

def _connect():
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        attempted_at TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        score INTEGER NOT NULL,
        correct INTEGER NOT NULL,
        total INTEGER NOT NULL,
        passed INTEGER NOT NULL
    )""")
    return con

def save_attempt(result, difficulty="Medium"):
    with _connect() as con:
        con.execute("INSERT INTO attempts(attempted_at,difficulty,score,correct,total,passed) VALUES(?,?,?,?,?,?)",
                    (datetime.now(timezone.utc).isoformat(timespec="seconds"), difficulty,
                     result["score"], result["correct"], result["total"], int(result["passed"])))

def recent_attempts(limit=25):
    with _connect() as con:
        rows = con.execute("""SELECT attempted_at AS Date, difficulty AS Difficulty,
            score AS Score, correct AS Correct, total AS Questions, passed AS Passed
            FROM attempts ORDER BY id DESC LIMIT ?""", (limit,)).fetchall()
    return [{"Date": r[0], "Difficulty": r[1], "Score": f"{r[2]}%",
             "Correct": r[3], "Questions": r[4], "Passed": "Yes" if r[5] else "No"} for r in rows]
