import json
import os
import re

SYSTEM_PROMPT = """You create accurate educational quizzes using only the supplied study material.
Return ONLY valid JSON: an array of objects with keys:
question (string), type ("mcq" or "true_false"), options (array of 4 strings for mcq, [] for true_false),
correct_answer (string matching one option or True/False), explanation (short string).
Do not invent facts not supported by the material. Avoid ambiguous questions."""

def _parse_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.I)
    start, end = text.find("["), text.rfind("]")
    if start < 0 or end < start:
        raise ValueError("The AI response did not contain a JSON question list.")
    data = json.loads(text[start:end+1])
    if not isinstance(data, list) or not data:
        raise ValueError("The AI returned an empty quiz.")
    clean = []
    for q in data:
        if not isinstance(q, dict) or not q.get("question") or not q.get("correct_answer"):
            continue
        typ = q.get("type", "mcq")
        options = q.get("options", [])
        if typ == "mcq" and (not isinstance(options, list) or len(options) < 2):
            continue
        clean.append({
            "question": str(q["question"]),
            "type": "true_false" if typ == "true_false" else "mcq",
            "options": [str(x) for x in options],
            "correct_answer": str(q["correct_answer"]),
            "explanation": str(q.get("explanation", "Review the relevant study material.")),
        })
    if not clean:
        raise ValueError("No valid questions could be read from the AI response.")
    return clean

def generate_quiz(material, count=5, difficulty="Medium", question_type="Multiple choice"):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured. Add it to .env or disable AI mode.")
    from groq import Groq
    client = Groq(api_key=api_key)
    prompt = f"""Create exactly {count} questions.
Difficulty: {difficulty}
Requested type: {question_type}
Study material:
{material[:18000]}"""
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        messages=[{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=3500,
    )
    return _parse_json(response.choices[0].message.content)

def fallback_quiz(material, count=5, difficulty="Medium", question_type="Multiple choice"):
    """Deterministic offline fallback: makes simple term-recognition checks from source sentences."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", material) if len(s.strip()) > 35]
    if not sentences:
        raise ValueError("Could not find enough complete sentences. Add more study material.")
    questions = []
    for idx, sentence in enumerate(sentences[:count]):
        words = re.findall(r"\b[A-Za-z][A-Za-z'-]{4,}\b", sentence)
        if len(words) < 2:
            continue
        answer = words[min(idx, len(words)-1)]
        question = f"Which key term appears in this statement: “{sentence[:180]}”?"
        distractors = []
        for other in words:
            if other.lower() != answer.lower() and other not in distractors:
                distractors.append(other)
        options = [answer] + distractors[:3]
        while len(options) < 4:
            options.append(f"Not stated {len(options)}")
        questions.append({
            "question": question,
            "type": "mcq",
            "options": options[:4],
            "correct_answer": answer,
            "explanation": "The correct term appears directly in the supplied sentence.",
        })
    if not questions:
        raise ValueError("Not enough suitable text to build a local quiz.")
    return questions
