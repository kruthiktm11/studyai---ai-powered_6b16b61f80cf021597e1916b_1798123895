# StudyAI – Study Material Upload and Content Processing Module

## 1. Introduction
The Study Material Upload and Content Processing Module is the first input stage of StudyAI. It allows students to submit academic resources in common document formats or paste notes directly. The module extracts readable text, validates it, assigns a unique identifier and stores it for later AI-powered learning operations.

## 2. Objectives
- Support PDF, DOCX and TXT uploads and direct text entry.
- Extract readable text from supported documents.
- Validate file type, size and extracted content.
- Generate a unique Material ID for every saved material.
- Persist material data using Firestore or local JSON fallback.

## 3. Technology Stack
Frontend: HTML, CSS and JavaScript (can be integrated into the React frontend).  
Backend: Python Flask and Flask-CORS.  
Extraction: pypdf and python-docx.  
Persistence: Firebase Firestore, with local JSON fallback.

## 4. Processing Workflow
1. Student enters a title and subject.
2. Student uploads a supported document or pastes study text.
3. Flask receives the multipart form request.
4. The backend validates the extension and size.
5. The extraction service reads the document content.
6. The backend rejects empty or excessively large extracted content.
7. A unique Material ID and timestamp are generated.
8. The material is stored in Firestore or local JSON.
9. The interface displays the saved material and extracted-text preview.

## 5. Validation and Error Handling
The module accepts PDF, DOCX and TXT files up to 10 MB. Unsupported file types, unreadable files, empty extracted content and missing subjects produce descriptive errors. Uploaded temporary files are removed after processing.

## 6. Data Fields
Each material contains: material_id, title, subject, content, source_type, original_filename and created_at. The response also identifies the storage mode.

## 7. Scope and Limitations
This deliverable implements the material-ingestion stage. OCR for scanned PDFs, production authentication/authorization, malware scanning and advanced concurrent storage are not included. Firebase mode requires a securely configured service account. Local JSON is intended for demonstration and development.

## 8. Verification
Run the test cases in `TESTING_REPORT_TEMPLATE.md` and attach genuine screenshots. Do not report unexecuted tests as passed.

## 9. Conclusion
The module establishes the content-ingestion foundation for StudyAI. Its extracted and stored study materials can be used by subsequent summary, flashcard and quiz-generation modules.
