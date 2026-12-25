def grade_quiz(questions, answers, pass_mark=60):
    details = []
    correct = 0
    for i, q in enumerate(questions):
        selected = answers.get(str(i))
        expected = str(q["correct_answer"]).strip()
        is_correct = bool(selected) and selected.strip().casefold() == expected.casefold()
        correct += int(is_correct)
        details.append({
            "number": i + 1,
            "question": q["question"],
            "selected": selected,
            "correct_answer": expected,
            "is_correct": is_correct,
            "explanation": q.get("explanation", ""),
        })
    total = len(questions)
    score = round((correct / total) * 100) if total else 0
    return {"score": score, "correct": correct, "total": total,
            "passed": score >= pass_mark, "details": details}
