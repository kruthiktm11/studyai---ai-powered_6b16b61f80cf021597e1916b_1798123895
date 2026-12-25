# StudyAI – Deliverable 2: AI-Powered Summary and Flashcard Generation Module

## 1. Introduction
The AI-Powered Summary and Flashcard Generation Module transforms previously uploaded study materials into structured revision resources. It helps students revise lengthy notes through concise summaries, topic-wise notes, key concepts and question-answer flashcards.

## 2. Objectives
- Summarize uploaded study material into concise revision content.
- Organize information into topic-wise notes.
- Identify important concepts and definitions.
- Generate question-answer flashcards at Basic, Intermediate and Advanced levels.
- Retain generated results with the corresponding saved material.

## 3. Technology Stack
Frontend: HTML, CSS and JavaScript. Backend: Python Flask and Flask-CORS. AI integration: Groq Chat Completions API using `llama-3.3-70b-versatile`. HTTP client: Requests. Configuration: environment variables loaded from a local `.env` file. Storage: existing Firestore-first/local JSON storage.

## 4. Functional Workflow
1. Student uploads a PDF, DOCX or TXT file, or pastes notes using Deliverable 1.
2. The backend extracts and stores the study text with a unique Material ID.
3. Student selects a saved material, flashcard difficulty and card count.
4. The frontend sends a request to `/api/materials/<material_id>/generate`.
5. Flask retrieves the saved material and sends a constrained JSON-generation prompt to Groq.
6. The model returns a summary, topic-wise revision notes, key concepts and flashcards.
7. The backend validates the response shape and stores it with the source material.
8. The frontend displays the generated learning resources.

## 5. Main Features
- **AI Summary:** concise overview of the uploaded material.
- **Topic-wise Revision Notes:** grouped topics with short explanations.
- **Key Concepts:** important terms and definitions.
- **Flashcards:** question-answer pairs with topic labels and difficulty.
- **Difficulty Selection:** Basic, Intermediate or Advanced.
- **Card Count:** student can request 3–20 flashcards.
- **Offline Fallback:** when no Groq key is configured, a clearly labelled extractive fallback demonstrates the workflow. This fallback is not presented as LLM-generated output.

## 6. API Design
`POST /api/materials/<material_id>/generate` accepts JSON fields `difficulty` and `flashcard_count`. It returns `learning_content` containing `summary`, `revision_notes`, `key_concepts`, `flashcards`, provider/model metadata and a notice when offline fallback is used.

## 7. Configuration and Security
The Groq key is read only by the backend from `GROQ_API_KEY`; it is never exposed to browser JavaScript. A local `.env.example` is provided. The actual `.env` file is excluded from submission and version control.

## 8. Scope and Limitations
The module processes extracted text and does not perform OCR on scanned PDFs. The offline fallback uses extractive heuristics and does not provide the reasoning quality of the LLM. Groq generation requires a valid API key, internet connectivity and API availability. The prototype does not include production authentication, authorization or rate limiting.

## 9. Verification
Use the testing checklist in `README.md`. Record only tests actually executed and attach genuine screenshots of generated summaries, revision notes and flashcards.

## 10. Conclusion
Deliverable 2 extends the StudyAI material library into an interactive revision workspace. Students can generate and retain structured learning resources from saved notes, with Groq-powered generation when configured and a transparent offline demonstration mode otherwise.
