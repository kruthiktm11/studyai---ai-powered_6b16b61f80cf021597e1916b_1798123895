import os, uuid
from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv
from services.material_reader import extract_text
from services.quiz_generator import generate_quiz
from services.evaluator import evaluate_quiz

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/generate")
def api_generate():
    uploaded = request.files.get("material")
    pasted = request.form.get("material_text", "").strip()
    if uploaded and uploaded.filename:
        try:
            material = extract_text(uploaded)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
    else:
        material = pasted
    if len(material.strip()) < 80:
        return jsonify({"error": "Upload a PDF/DOCX/TXT file or paste at least 80 characters of study material."}), 400

    qtype = request.form.get("question_type", "mixed")
    try:
        count = max(1, min(20, int(request.form.get("count", "10"))))
    except ValueError:
        count = 10
    difficulty = request.form.get("difficulty", "medium")
    try:
        quiz = generate_quiz(material, qtype, count, difficulty)
    except Exception as exc:
        return jsonify({"error": f"Quiz generation failed: {exc}"}), 500

    quiz_id = str(uuid.uuid4())
    session["quiz_id"] = quiz_id
    session["quiz"] = quiz
    return jsonify({"quiz_id": quiz_id, "title": quiz.get("title", "Generated Quiz"),
                    "questions": quiz["questions"]})

@app.post("/api/submit")
def api_submit():
    data = request.get_json(silent=True) or {}
    quiz = session.get("quiz")
    if not quiz or data.get("quiz_id") != session.get("quiz_id"):
        return jsonify({"error": "Quiz session not found. Generate a new quiz."}), 400
    result = evaluate_quiz(quiz["questions"], data.get("answers", {}))
    return jsonify(result)

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG", "false").lower()=="true")
