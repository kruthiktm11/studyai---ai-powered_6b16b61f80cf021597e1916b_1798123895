# StudyAI – Deliverables 1 & 2

StudyAI accepts study materials and turns saved content into summaries, topic-wise revision notes, key concepts and flashcards.

## Deliverable 1 – Study Material Upload and Content Processing
- Upload PDF, DOCX and TXT files (maximum 10 MB), or paste notes.
- Extract text using pypdf and python-docx; validate content and assign a unique Material ID.
- Save to Firebase Firestore when configured, otherwise use local JSON storage.

## Deliverable 2 – AI Summary and Flashcard Generation
- Generate a concise summary from a saved study material.
- Create topic-wise revision notes and a list of key concepts/definitions.
- Generate 3–20 question-and-answer flashcards at Basic, Intermediate or Advanced difficulty.
- Uses Groq API with `llama-3.3-70b-versatile` when `GROQ_API_KEY` is configured.
- Includes a clearly labelled offline extractive fallback so the module can be demonstrated without an API key.
- Saves generated learning content with its source material.

## Requirements
- Python 3.10+ and pip
- Internet connection and a Groq API key for live AI generation (optional for offline fallback)

## Run on Windows
1. Extract the ZIP file.
2. Open Command Prompt in `StudyAI_Deliverable_1\backend`. In File Explorer, open the backend folder, click the address bar, type `cmd`, and press Enter.
3. Create and activate a virtual environment:
   ```bat
   py -m venv .venv
   .venv\Scripts\activate
   ```
4. Install dependencies:
   ```bat
   python -m pip install -r requirements.txt
   ```
5. Optional live AI setup: copy `.env.example` to `.env`, open `.env` in Notepad, and replace `your_groq_api_key_here` with your own Groq API key. Keep `.env` private; do not upload it to GitHub or include it in the submission ZIP.
6. Start the app:
   ```bat
   python app.py
   ```
7. Open `http://127.0.0.1:5000` in Chrome. Upload a study PDF or use an existing saved material, then click **Generate summary & flashcards**.

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| POST | `/api/materials` | Upload a file or submit pasted text |
| GET | `/api/materials` | List saved materials |
| GET | `/api/materials/<material_id>` | Get one material |
| POST | `/api/materials/<material_id>/generate` | Generate summary, revision notes, concepts and flashcards |
| DELETE | `/api/materials/<material_id>` | Delete one material |

### Generate endpoint
Send JSON to `/api/materials/<material_id>/generate`:
```json
{"difficulty":"Intermediate","flashcard_count":10}
```
Allowed difficulty values: `Basic`, `Intermediate`, `Advanced`. Flashcard count is limited to 3–20.

## Firebase (optional)
Set `GOOGLE_APPLICATION_CREDENTIALS` to a secure service-account JSON path. Never commit credentials. The local JSON fallback is suitable for a classroom prototype, not concurrent production use.

## Testing checklist
- [ ] Upload PDF, DOCX and TXT materials.
- [ ] Confirm each receives a Material ID and appears in Saved Study Materials.
- [ ] Generate a summary and topic-wise revision notes.
- [ ] Confirm key concepts/definitions appear.
- [ ] Generate flashcards at all three difficulty levels.
- [ ] Confirm selected card count is respected (3–20).
- [ ] Restart the server and confirm saved materials and generated content remain.
- [ ] With a Groq key, confirm provider/model reports Groq / Llama 3.3 70B. Without a key, confirm the UI labels the offline fallback.

## Security and limitations
Do not place API keys in frontend code or commit `.env`. The starter app has no production user authentication, per-user authorization, rate limiting or malware scanning. Offline fallback is extractive and is not equivalent to an LLM; configure Groq for the specified AI model.
