# StudyAI — Milestone 3: AI Quiz Generation & Automated Assessment

This is a complete, runnable Milestone 3 module for the StudyAI learning application.

## Features
- Generate multiple-choice quizzes from pasted study material using Groq.
- Select question count and difficulty.
- True/False, multiple-choice, and mixed quiz mode requests.
- Automatic grading with percentage score and pass/fail status.
- Per-question answer review and explanations.
- SQLite-backed attempt history.
- Offline fallback quiz mode when Groq is not configured.
- Unit tests for scoring logic.

## Setup
1. Install Python 3.10 or newer.
2. Create a virtual environment:
   `python -m venv .venv`
3. Activate it, then install:
   `pip install -r requirements.txt`
4. Copy `.env.example` to `.env`.
5. Add your own Groq key to `GROQ_API_KEY` in `.env`.
6. Run:
   `streamlit run app.py`

Do not upload `.env` or share your API key. Upload `.env.example` only.

## Tests
Run:
`python -m unittest discover -s tests -v`

## How to use
Paste at least 80 characters of notes, choose settings, and click Generate quiz. Answer the questions and submit to view the score, correct answers, and explanations.

## Model configuration
Default model: `llama-3.3-70b-versatile`. Override with `GROQ_MODEL` in `.env` if your Groq account uses a different currently available model.

## Project structure
- `app.py` — Streamlit user interface
- `studyai_quiz/generator.py` — Groq prompt, response validation, and offline fallback
- `studyai_quiz/evaluator.py` — answer grading and score calculation
- `studyai_quiz/storage.py` — SQLite attempt history
- `tests/` — unit tests
- `.env.example` — safe environment-variable template

## Submission note
This ZIP is a standalone Milestone 3 module. If your institution requires Milestone 3 to be merged into the exact Milestone 2 source tree, merge these files into that source project and test the combined application before submitting.
