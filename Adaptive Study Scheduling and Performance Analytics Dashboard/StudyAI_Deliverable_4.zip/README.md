# StudyAI — Deliverable 4
## Adaptive Study Scheduling and Performance Analytics Dashboard

This is a self-contained Flask module that can run locally. It provides:
- PDF/TXT/Markdown study-material upload and basic topic extraction.
- Personalised seven-day study plan with daily study-hour input and optional exam date.
- Weak-topic prioritisation based on saved quiz results (average below 60%).
- Quiz-performance history and a Chart.js analytics chart.
- SQLite persistence; data remains after restarting the app.
- Optional Groq plan generation. If no API key is configured or the API is unavailable, the built-in local planner still works.

## Requirements
- Python 3.10+
- Internet connection only for the Chart.js CDN and optional Groq AI mode.

## Run on Windows
1. Extract the ZIP.
2. Open the extracted `StudyAI_Deliverable_4` folder in VS Code.
3. Open Terminal in that folder.
4. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .venv\\Scripts\\Activate.ps1
   ```
   If PowerShell blocks activation, run:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .venv\\Scripts\\Activate.ps1
   ```
5. Install packages:
   ```powershell
   py -m pip install -r requirements.txt
   ```
6. Copy `.env.example` to `.env`. For AI-generated schedules, add your Groq key to `GROQ_API_KEY`. The app works without it.
7. Start:
   ```powershell
   py app.py
   ```
8. Open http://127.0.0.1:5000

## Run on macOS/Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python app.py
```
Open http://127.0.0.1:5000

## Demo sequence
1. Upload a `.pdf`, `.txt`, or `.md` study note.
2. Choose study hours per day and optionally select an exam date.
3. Click **Generate adaptive study plan**.
4. Enter a topic and score in **Record quiz performance**.
5. Add a low score (for example 4/10) and a higher score (8/10) for another topic.
6. Review the analytics chart, quiz history, and weak-topic indicators.
7. Generate the plan again; topics with average below 60% are prioritised.

## Notes and limitations
- Topic extraction is a lightweight heading/keyword heuristic, not a full semantic syllabus parser.
- Groq is optional. Keep API keys private and never upload `.env`.
- This deliverable stores quiz scores entered here; it does not automatically import quiz history from Deliverable 3. Connect the modules through the `/api/analytics` endpoint or a shared database in the final integrated application.
- Local fallback scheduling is deterministic and functional without network access or API credentials.
