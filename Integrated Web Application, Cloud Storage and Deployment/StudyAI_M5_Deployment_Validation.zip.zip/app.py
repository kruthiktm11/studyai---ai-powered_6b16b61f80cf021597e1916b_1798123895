import os
import sqlite3
from datetime import datetime, date, timedelta
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, jsonify, request, render_template

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("DATABASE_PATH", BASE_DIR / "data" / "studyai.db"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            confidence INTEGER NOT NULL DEFAULT 3 CHECK(confidence BETWEEN 1 AND 5),
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            score INTEGER NOT NULL CHECK(score BETWEEN 0 AND 100),
            total INTEGER NOT NULL CHECK(total > 0),
            correct INTEGER NOT NULL CHECK(correct BETWEEN 0 AND total),
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            session_date TEXT NOT NULL,
            minutes INTEGER NOT NULL CHECK(minutes > 0),
            completed INTEGER NOT NULL DEFAULT 0 CHECK(completed IN (0,1))
        );
        """)
        if db.execute("SELECT COUNT(*) FROM topics").fetchone()[0] == 0:
            now = datetime.now(timezone.utc).isoformat(timespec="seconds")
            db.executemany(
                "INSERT INTO topics(name, confidence, created_at) VALUES(?,?,?)",
                [("Networks", 3, now), ("DBMS", 2, now), ("Operating Systems", 4, now)]
            )

def make_plan(topics, days=7, weak_topics=None):
    weak = set(weak_topics or [])
    if not topics:
        topics = ["General revision"]
    days = max(1, min(int(days), 30))
    start = date.today()
    plan = []
    for i in range(days):
        topic = topics[i % len(topics)]
        if weak and i < len(weak):
            topic = sorted(weak)[i % len(weak)]
        plan.append({
            "day": i + 1,
            "date": (start + timedelta(days=i)).isoformat(),
            "focus": topic,
            "minutes": 45 if topic in weak else 30,
            "activity": "Practice questions and revise key concepts" if topic in weak else "Study notes and complete a short review"
        })
    return plan

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    try:
        with get_db() as db:
            db.execute("SELECT 1").fetchone()
        return jsonify(status="ok", database="connected", timestamp=datetime.now(timezone.utc).isoformat() + "Z")
    except sqlite3.Error:
        app.logger.exception("Health check database failure")
        return jsonify(status="error", database="unavailable"), 503

@app.get("/api/topics")
def topics():
    with get_db() as db:
        rows = db.execute("SELECT id,name,confidence FROM topics ORDER BY name").fetchall()
    return jsonify([dict(row) for row in rows])

@app.post("/api/topics")
def add_topic():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    confidence = data.get("confidence", 3)
    if not name or len(name) > 100:
        return jsonify(error="Topic name is required (maximum 100 characters)."), 400
    try:
        confidence = int(confidence)
        if not 1 <= confidence <= 5:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify(error="Confidence must be an integer from 1 to 5."), 400
    try:
        with get_db() as db:
            cur = db.execute(
                "INSERT INTO topics(name,confidence,created_at) VALUES(?,?,?)",
                (name, confidence, datetime.now(timezone.utc).isoformat(timespec="seconds"))
            )
            topic_id = cur.lastrowid
        return jsonify(id=topic_id, name=name, confidence=confidence), 201
    except sqlite3.IntegrityError:
        return jsonify(error="That topic already exists."), 409

@app.post("/api/schedule")
def schedule():
    data = request.get_json(silent=True) or {}
    topics_in = data.get("topics")
    if not isinstance(topics_in, list) or any(not isinstance(x, str) for x in topics_in):
        return jsonify(error="topics must be a list of topic names."), 400
    try:
        days = int(data.get("days", 7))
        if not 1 <= days <= 30:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify(error="days must be between 1 and 30."), 400
    weak = data.get("weak_topics", [])
    if not isinstance(weak, list) or any(not isinstance(x, str) for x in weak):
        return jsonify(error="weak_topics must be a list."), 400
    return jsonify(plan=make_plan(topics_in, days, weak))

@app.post("/api/quiz-results")
def save_quiz():
    data = request.get_json(silent=True) or {}
    topic = str(data.get("topic", "")).strip()
    try:
        correct, total = int(data.get("correct")), int(data.get("total"))
        if not topic or len(topic) > 100 or total <= 0 or not 0 <= correct <= total:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify(error="Provide a topic, total > 0, and correct between 0 and total."), 400
    score = round(correct / total * 100)
    with get_db() as db:
        cur = db.execute(
            "INSERT INTO quiz_results(topic,score,total,correct,created_at) VALUES(?,?,?,?,?)",
            (topic, score, total, correct, datetime.now(timezone.utc).isoformat(timespec="seconds"))
        )
        result_id = cur.lastrowid
    return jsonify(id=result_id, topic=topic, score=score, correct=correct, total=total), 201

@app.get("/api/analytics")
def analytics():
    with get_db() as db:
        results = db.execute(
            "SELECT topic, ROUND(AVG(score),1) AS average_score, COUNT(*) AS attempts "
            "FROM quiz_results GROUP BY topic ORDER BY topic"
        ).fetchall()
        overall = db.execute("SELECT ROUND(AVG(score),1) FROM quiz_results").fetchone()[0]
        attempts = db.execute("SELECT COUNT(*) FROM quiz_results").fetchone()[0]
    return jsonify(overall_average=overall or 0, attempts=attempts, by_topic=[dict(r) for r in results])

@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/api/") or request.path == "/health":
        return jsonify(error="Resource not found."), 404
    return "Page not found", 404

@app.errorhandler(500)
def server_error(_error):
    app.logger.exception("Unhandled server error")
    if request.path.startswith("/api/"):
        return jsonify(error="An unexpected server error occurred."), 500
    return "An unexpected server error occurred.", 500

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
