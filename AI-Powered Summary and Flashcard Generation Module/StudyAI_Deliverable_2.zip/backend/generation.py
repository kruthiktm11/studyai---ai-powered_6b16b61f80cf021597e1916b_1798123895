"""AI summary and flashcard generation using Groq, with a transparent offline fallback."""
import json
import os
import re

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


def _offline_generate(content: str, difficulty: str, count: int) -> dict:
    """Create useful deterministic revision content when no Groq key is configured."""
    clean = re.sub(r"\s+", " ", content).strip()
    sentences = [s.strip(" •-*\t") for s in re.split(r"(?<=[.!?])\s+|\n+", content) if len(s.strip()) >= 25]
    if not sentences:
        sentences = [clean[i:i + 220].strip() for i in range(0, len(clean), 220) if clean[i:i + 220].strip()]
    chosen = sentences[:12]
    summary = " ".join(chosen[:6])
    if len(summary) > 1800:
        summary = summary[:1797].rsplit(" ", 1)[0] + "..."
    # Prefer definition-like statements, then meaningful sentences.
    definition_lines = re.findall(r"[^\n.!?]{2,100}\s+(?:is|are|means|refers to|defined as)\s+[^\n.!?]{8,220}[.!?]?", content, flags=re.I)
    concepts = []
    for line in definition_lines[:10]:
        concepts.append(line.strip())
    if not concepts:
        concepts = chosen[:6]
    cards = []
    for i, sentence in enumerate(chosen[:count], 1):
        question = f"{difficulty} review: What is the main idea of this statement?"
        cards.append({"question": question, "answer": sentence, "topic": "Key concepts", "difficulty": difficulty})
    # Build topic-wise notes from headings and likely topic labels.
    headings = [x.strip(" #:-\t") for x in re.findall(r"(?m)^\s*(?:#{1,6}\s*)?([A-Z][A-Za-z0-9 &()/,-]{2,65})\s*:?\s*$", content) if len(x.strip()) > 2]
    topics = []
    for heading in headings[:8]:
        topics.append({"topic": heading, "notes": "Review the related explanations and examples in the uploaded material."})
    if not topics:
        topics = [{"topic": "Core study points", "notes": s} for s in chosen[:5]]
    return {
        "summary": summary or clean[:1000],
        "revision_notes": topics,
        "key_concepts": concepts[:10],
        "flashcards": cards,
        "provider": "offline_fallback",
        "model": "Local extractive generator"
    }


def generate_learning_content(content: str, difficulty: str = "Intermediate", count: int = 10) -> dict:
    difficulty = difficulty if difficulty in {"Basic", "Intermediate", "Advanced"} else "Intermediate"
    count = max(3, min(int(count), 20))
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        result = _offline_generate(content, difficulty, count)
        result["notice"] = "GROQ_API_KEY is not configured. This result was generated using the built-in offline fallback. Add your Groq API key to enable Llama 3.3 70B AI generation."
        return result

    import requests
    prompt = f'''You are StudyAI, an accurate academic study assistant. Use ONLY the supplied study material; do not invent facts. Return valid JSON only with this exact shape:
{{"summary":"...", "revision_notes":[{{"topic":"...","notes":"..."}}], "key_concepts":["..."], "flashcards":[{{"question":"...","answer":"...","topic":"...","difficulty":"{difficulty}"}}]}}
Create a concise but useful summary, topic-wise revision notes, key terms with definitions, and exactly {count} question-answer flashcards at {difficulty} difficulty. Make questions specific and answers informative. Avoid duplicate cards.
STUDY MATERIAL:\n{content[:24000]}'''
    response = requests.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": MODEL, "temperature": 0.2, "response_format": {"type": "json_object"},
              "messages": [{"role": "user", "content": prompt}]},
        timeout=90,
    )
    if response.status_code >= 400:
        try:
            detail = response.json().get("error", {}).get("message", "Groq request failed")
        except Exception:
            detail = "Groq request failed"
        raise RuntimeError(f"Groq API error ({response.status_code}): {detail}")
    payload = response.json()
    raw = payload["choices"][0]["message"]["content"]
    try:
        result = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("The AI returned an unreadable response. Please try generating again.") from exc
    for key in ("summary", "revision_notes", "key_concepts", "flashcards"):
        if key not in result:
            raise RuntimeError("The AI response was incomplete. Please try again.")
    result["provider"] = "groq"
    result["model"] = MODEL
    return result
