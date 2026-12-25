# StudyAI – Deliverable 3
## AI Quiz Generation and Automated Assessment Module

This standalone Flask module generates quizzes from uploaded study material and evaluates submitted answers.

### Features
- Upload PDF, DOCX or TXT study notes, or paste text.
- Select MCQ, True/False, Short Answer or Mixed format.
- Select 5, 10, 15 or 20 questions and easy/medium/hard difficulty.
- Groq API integration using the Llama 3.3 70B Versatile model by default.
- Automatic scoring, percentage, correct answers and explanations.
- Topic-wise performance and weak-topic identification.

### Setup (Windows PowerShell)
1. Extract the ZIP.
2. Open the extracted folder in VS Code.
3. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Install packages:
   ```powershell
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env`.
6. Open `.env` and replace `your_groq_api_key_here` with your Groq API key. Never upload `.env` to GitHub or submit it in the ZIP.
7. Start the application:
   ```powershell
   python app.py
   ```
8. Open http://127.0.0.1:5000

### Linux / macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add GROQ_API_KEY
python app.py
```

### API endpoints
- `GET /` – quiz interface
- `POST /api/generate` – accepts multipart form fields `material` or `material_text`, `question_type`, `count`, `difficulty`
- `POST /api/submit` – accepts JSON `{ "quiz_id": "...", "answers": {"q1": "..."} }`
- `GET /health` – health check

### Assessment logic
MCQ and True/False answers are checked against the generated answer. Short answers use normalized exact phrase matching; semantic grading is not implemented in this deliverable. Weak topics are topics with less than 60% accuracy in the attempt.

### Important notes
- A valid Groq API key and internet access are required for quiz generation.
- The module stores the active quiz in the Flask session; this is a lightweight single-user demo implementation.
- Review generated questions before using them for formal grading. AI output may contain errors.
