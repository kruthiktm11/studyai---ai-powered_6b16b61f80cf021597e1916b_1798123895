# StudyAI – Deliverable 1: Study Material Upload and Content Processing

## Features
- Upload PDF, DOCX and TXT study files, or paste notes directly.
- Extract text with `pypdf` and `python-docx`.
- Validate file extensions, empty content and file size (10 MB).
- Generate a unique `MAT-XXXXXXXXXX` material ID.
- Save material metadata and extracted text to Firebase Firestore when configured.
- Automatically use local `backend/materials.json` storage when Firebase is not configured or unavailable.
- List, view preview, retrieve and delete saved materials.

## Requirements
- Python 3.10+
- pip

## Run locally
1. Open a terminal in the `backend` folder.
2. Create and activate a virtual environment:
   - Windows: `py -m venv .venv`
   - Windows PowerShell: `.venv\Scripts\Activate.ps1`
   - macOS/Linux: `python3 -m venv .venv && source .venv/bin/activate`
3. Install dependencies:
   `pip install -r requirements.txt`
4. Start the server:
   `python app.py`
5. Open `http://127.0.0.1:5000` in a browser.

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| POST | `/api/materials` | Upload a file or submit pasted text |
| GET | `/api/materials` | List saved materials |
| GET | `/api/materials/<material_id>` | Get one material |
| DELETE | `/api/materials/<material_id>` | Delete one material |

### POST `/api/materials`
Send `multipart/form-data` with:
- `subject` (required)
- `title` (optional)
- `file` (optional PDF/DOCX/TXT)
- `text` (optional pasted content)

Provide either a file or pasted text. If both are provided, the uploaded file is processed.

## Optional Firebase Firestore setup
1. Create/configure a Firebase project and enable Firestore.
2. Create a service account key in Firebase Console.
3. Store the key securely outside this repository.
4. Set `GOOGLE_APPLICATION_CREDENTIALS` to the absolute path of the key file.
5. Restart the Flask server.

Never commit service-account keys, `.env` files containing secrets, or API keys to GitHub. For a production multi-user application, add Firebase Authentication and verify each user's ID token on the backend, then store each user's records under an authenticated owner UID. This starter deliverable does not yet implement user authentication or production authorization.

## Test checklist
- [ ] Upload a text-based PDF and verify extracted text.
- [ ] Upload a DOCX containing paragraphs and a table.
- [ ] Upload a UTF-8 TXT file.
- [ ] Paste notes without selecting a file.
- [ ] Try an unsupported extension and confirm a helpful error.
- [ ] Try an empty or image-only PDF and confirm a helpful error.
- [ ] Try a file larger than 10 MB and confirm rejection.
- [ ] Confirm each saved item receives a unique Material ID.
- [ ] Restart the server and confirm locally stored materials remain.
- [ ] If Firebase is configured, verify the document appears in `study_materials`.

## Important implementation notes
- PDF text extraction works for text-based PDFs; scanned/image-only PDFs need OCR, which is not included.
- Local JSON is suitable for a classroom prototype, not concurrent production workloads.
- Upload files are processed temporarily and removed after extraction.
- Add authentication, authorization, rate limiting, malware scanning and stronger production validation before public deployment.
