import os, re, json, sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
DATA_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(exist_ok=True)
DB_PATH = Path(os.getenv("DATABASE_PATH", DATA_DIR / "studyai.db"))
ALLOWED_EXTENSIONS = {"txt", "pdf", "md"}

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "studyai-local-development-key")
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS materials(
            id INTEGER PRIMARY KEY AUTOINCREMENT, filename TEXT NOT NULL,
            topics TEXT NOT NULL, uploaded_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS plans(
            id INTEGER PRIMARY KEY AUTOINCREMENT, start_date TEXT NOT NULL,
            exam_date TEXT, hours_per_day REAL NOT NULL, plan_json TEXT NOT NULL,
            created_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS quiz_results(
            id INTEGER PRIMARY KEY AUTOINCREMENT, topic TEXT NOT NULL,
            score REAL NOT NULL, total REAL NOT NULL, taken_at TEXT NOT NULL)""")

def allowed(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text(path):
    suffix = path.suffix.lower()
    if suffix == ".txt" or suffix == ".md":
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
            return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
        except ImportError:
            raise RuntimeError("PDF reading needs pypdf. Install requirements.txt and retry.")
    return ""

def find_topics(text):
    # Lightweight fallback topic extraction: headings and repeated meaningful terms.
    lines = [re.sub(r"^[#\d.\-\s]+", "", x).strip(" :") for x in text.splitlines()]
    headings = [x for x in lines if 3 <= len(x) <= 70 and
                (x.istitle() or x.isupper() or len(x.split()) <= 5)]
    stop = {"the","and","for","with","from","this","that","into","what","when","where",
            "which","will","have","has","are","was","were","their","about","using"}
    words = re.findall(r"[A-Za-z][A-Za-z0-9-]{3,}", text.lower())
    freq = {}
    for w in words:
        if w not in stop:
            freq[w] = freq.get(w, 0) + 1
    ranked = [w.title() for w, _ in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:12]]
    result = []
    for topic in headings + ranked:
        topic = topic[:70].strip()
        if topic and topic.lower() not in {x.lower() for x in result}:
            result.append(topic)
        if len(result) == 10:
            break
    return result or ["Core Concepts", "Important Definitions", "Problem Solving"]

def groq_plan(topics, hours, exam_date, weak_topics):
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        return None
    try:
        import requests
        prompt = f"""Create a practical 7-day study schedule as JSON only.
Topics: {topics}
Hours available each day: {hours}
Exam date: {exam_date or 'not specified'}
Prioritise weak topics: {weak_topics or 'none recorded'}.
Return an array of 7 objects with keys day, focus, tasks (array), hours, revision.
Keep each day within the available hours."""
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={"model": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                  "messages":[{"role":"user","content":prompt}],
                  "temperature":0.3},
            timeout=35)
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        match = re.search(r"\[.*\]", content, re.S)
        if not match:
            return None
        parsed = json.loads(match.group())
        if isinstance(parsed, list) and len(parsed) >= 7:
            return parsed[:7]
    except Exception as exc:
        app.logger.warning("Groq schedule unavailable; using local planner: %s", exc)
    return None

def make_plan(topics, hours, exam_date=None, weak_topics=None):
    weak = [w for w in (weak_topics or []) if w in topics]
    ordered = weak + [t for t in topics if t not in weak]
    if not ordered:
        ordered = ["Core Concepts", "Practice", "Revision"]
    plan = []
    for i in range(7):
        focus = ordered[i % len(ordered)]
        secondary = ordered[(i + 1) % len(ordered)] if len(ordered) > 1 else "Key definitions"
        plan.append({
            "day": f"Day {i+1}",
            "focus": focus,
            "tasks": [
                f"Study {focus} and write concise notes",
                f"Practise questions on {focus}",
                f"Review {secondary} for retention"
            ],
            "hours": round(float(hours), 1),
            "revision": "Finish with a 10-minute active-recall review."
        })
    return plan

@app.route("/", methods=["GET"])
def index():
    with db() as con:
        materials = con.execute("SELECT * FROM materials ORDER BY id DESC").fetchall()
        latest = con.execute("SELECT * FROM plans ORDER BY id DESC LIMIT 1").fetchone()
        results = con.execute("SELECT * FROM quiz_results ORDER BY id DESC LIMIT 8").fetchall()
        all_results = con.execute("SELECT topic, AVG(score * 100.0 / total) AS pct, COUNT(*) AS attempts FROM quiz_results GROUP BY topic ORDER BY pct ASC").fetchall()
    plan = json.loads(latest["plan_json"]) if latest else []
    weak = [r["topic"] for r in all_results if r["pct"] < 60]
    return render_template("index.html", materials=materials, plan=plan, results=results,
                           analytics=all_results, weak_topics=weak)

@app.route("/upload", methods=["POST"])
def upload():
    f = request.files.get("material")
    if not f or not f.filename:
        flash("Choose a PDF, TXT, or Markdown study file first.", "error")
        return redirect(url_for("index"))
    if not allowed(f.filename):
        flash("Unsupported file type. Upload PDF, TXT, or MD.", "error")
        return redirect(url_for("index"))
    name = secure_filename(f.filename)
    target = UPLOAD_DIR / name
    # avoid overwriting a prior upload
    if target.exists():
        target = UPLOAD_DIR / f"{target.stem}_{datetime.now().strftime('%Y%m%d%H%M%S')}{target.suffix}"
    f.save(target)
    try:
        text = extract_text(target)
        topics = find_topics(text)
        with db() as con:
            con.execute("INSERT INTO materials(filename,topics,uploaded_at) VALUES(?,?,?)",
                        (target.name, json.dumps(topics), datetime.now().isoformat(timespec="seconds")))
        flash(f"Uploaded {target.name}. Extracted {len(topics)} study topics.", "success")
    except Exception as exc:
        target.unlink(missing_ok=True)
        flash(str(exc), "error")
    return redirect(url_for("index"))

@app.route("/generate-plan", methods=["POST"])
def generate_plan():
    try:
        hours = float(request.form.get("hours_per_day", "2"))
        if not 0.5 <= hours <= 12:
            raise ValueError
    except ValueError:
        flash("Daily study hours must be between 0.5 and 12.", "error")
        return redirect(url_for("index"))
    exam_date = request.form.get("exam_date") or None
    if exam_date:
        try:
            date.fromisoformat(exam_date)
        except ValueError:
            flash("Enter a valid exam date.", "error")
            return redirect(url_for("index"))
    with db() as con:
        material = con.execute("SELECT * FROM materials ORDER BY id DESC LIMIT 1").fetchone()
        results = con.execute("SELECT topic, AVG(score * 100.0 / total) AS pct FROM quiz_results GROUP BY topic").fetchall()
        weak = [r["topic"] for r in results if r["pct"] < 60]
    topics = json.loads(material["topics"]) if material else ["Core Concepts", "Important Definitions", "Problem Solving"]
    generated = groq_plan(topics, hours, exam_date, weak) or make_plan(topics, hours, exam_date, weak)
    with db() as con:
        con.execute("INSERT INTO plans(start_date,exam_date,hours_per_day,plan_json,created_at) VALUES(?,?,?,?,?)",
                    (date.today().isoformat(), exam_date, hours, json.dumps(generated), datetime.now().isoformat(timespec="seconds")))
    flash("Your personalised 7-day study plan is ready.", "success")
    return redirect(url_for("index"))

@app.route("/add-result", methods=["POST"])
def add_result():
    topic = (request.form.get("topic") or "").strip()[:80]
    try:
        score, total = float(request.form.get("score")), float(request.form.get("total"))
        if not topic or total <= 0 or score < 0 or score > total:
            raise ValueError
    except (ValueError, TypeError):
        flash("Enter a topic and a valid score (0 ≤ score ≤ total; total must be positive).", "error")
        return redirect(url_for("index"))
    with db() as con:
        con.execute("INSERT INTO quiz_results(topic,score,total,taken_at) VALUES(?,?,?,?)",
                    (topic, score, total, datetime.now().isoformat(timespec="seconds")))
    flash("Quiz result saved. Analytics and weak-topic indicators updated.", "success")
    return redirect(url_for("index"))

@app.route("/api/analytics")
def api_analytics():
    with db() as con:
        rows = con.execute("""SELECT topic, ROUND(AVG(score*100.0/total),1) pct,
                              COUNT(*) attempts FROM quiz_results
                              GROUP BY topic ORDER BY pct ASC""").fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/health")
def health():
    return jsonify(status="ok", app="StudyAI Deliverable 4")

@app.errorhandler(413)
def too_large(_):
    flash("File is too large. Maximum upload size is 12 MB.", "error")
    return redirect(url_for("index"))

init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
