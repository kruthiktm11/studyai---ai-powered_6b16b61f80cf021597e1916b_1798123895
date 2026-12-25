import json, os, re
from groq import Groq

SYSTEM_PROMPT = """You create accurate educational quizzes strictly from supplied study material.
Return ONLY valid JSON with this exact structure:
{"title":"...","questions":[
 {"id":"q1","type":"mcq","topic":"...","question":"...","options":["...","...","...","..."],"answer":"exact option text","explanation":"..."},
 {"id":"q2","type":"true_false","topic":"...","question":"A complete statement.","options":["True","False"],"answer":"True","explanation":"..."},
 {"id":"q3","type":"short_answer","topic":"...","question":"...","options":[],"answer":"...","explanation":"..."}
]}
Use only facts supported by the material. Every MCQ must have exactly four distinct options and one correct answer. True/False must have two options. Short answers need a concise expected answer. Avoid duplicate questions. Include topic for every question. Do not use markdown fences."""

def _clean_json(text):
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.I)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("The AI response was not valid JSON.")
    return json.loads(text[start:end+1])

def generate_quiz(material, question_type="mixed", count=10, difficulty="medium"):
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    type_instruction = {
        "mcq": "All questions must be multiple-choice.",
        "true_false": "All questions must be true/false.",
        "short_answer": "All questions must be short-answer.",
        "mixed": "Use a balanced mix of MCQ, true/false and short-answer questions."
    }.get(question_type, "Use a balanced mix of question types.")
    prompt = f"""Create exactly {count} questions at {difficulty} difficulty.
Question format: {type_instruction}
Study material:
{material[:24000]}"""
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        temperature=0.25,
        response_format={"type": "json_object"},
        messages=[{"role":"system","content":SYSTEM_PROMPT},{"role":"user","content":prompt}],
    )
    quiz = _clean_json(response.choices[0].message.content)
    questions = quiz.get("questions", [])
    if len(questions) != count:
        raise ValueError(f"AI returned {len(questions)} questions instead of {count}. Please try again.")
    allowed = {"mcq", "true_false", "short_answer"}
    for i, q in enumerate(questions):
        q["id"] = str(q.get("id") or f"q{i+1}")
        if q.get("type") not in allowed:
            raise ValueError("AI returned an unsupported question type.")
        if q["type"] == "mcq" and len(q.get("options", [])) != 4:
            raise ValueError("An MCQ did not contain four options. Please regenerate.")
        if q["type"] == "true_false":
            q["options"] = ["True", "False"]
        q.setdefault("topic", "General")
        q.setdefault("explanation", "")
    return {"title": quiz.get("title", "StudyAI Practice Quiz"), "questions": questions}
