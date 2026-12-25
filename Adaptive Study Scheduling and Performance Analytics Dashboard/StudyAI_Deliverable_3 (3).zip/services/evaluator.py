import re

def normalize(value):
    return re.sub(r"\s+", " ", str(value or "").strip().lower())

def evaluate_quiz(questions, answers):
    results = []
    score = 0
    topic_stats = {}
    for q in questions:
        qid = q["id"]
        submitted = str(answers.get(qid, "")).strip()
        expected = str(q.get("answer", "")).strip()
        qtype = q.get("type")
        if qtype == "short_answer":
            # Transparent baseline matching; AI-generated expected answers may be phrases.
            correct = normalize(submitted) == normalize(expected)
        else:
            correct = normalize(submitted) == normalize(expected)
        if correct:
            score += 1
        topic = q.get("topic", "General")
        stat = topic_stats.setdefault(topic, {"correct": 0, "total": 0})
        stat["total"] += 1
        stat["correct"] += int(correct)
        results.append({
            "id": qid, "question": q.get("question", ""),
            "submitted": submitted, "correct_answer": expected,
            "correct": correct, "explanation": q.get("explanation", ""),
            "topic": topic
        })
    weak_topics = [
        {"topic": topic, "accuracy": round(100 * s["correct"] / s["total"])}
        for topic, s in topic_stats.items() if s["correct"] / s["total"] < 0.6
    ]
    total = len(questions)
    return {
        "score": score, "total": total,
        "percentage": round(100 * score / total) if total else 0,
        "results": results, "topic_stats": topic_stats,
        "weak_topics": weak_topics
    }
