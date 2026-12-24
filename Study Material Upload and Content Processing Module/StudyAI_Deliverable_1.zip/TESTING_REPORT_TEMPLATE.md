# StudyAI – Deliverable 1 Testing Report

**Project:** StudyAI – AI-Powered Personalized Learning and Assessment Platform  
**Module:** Study Material Upload and Content Processing  
**Tester:** ____________________  
**Date:** ____________________

## Test results

| Test ID | Scenario | Expected result | Actual result | Status |
|---|---|---|---|---|
| TC-01 | Upload valid PDF | Text extracted and material saved | To be recorded | Not run |
| TC-02 | Upload valid DOCX | Paragraph/table text extracted | To be recorded | Not run |
| TC-03 | Upload valid TXT | Text extracted and saved | To be recorded | Not run |
| TC-04 | Paste study notes | Pasted text saved | To be recorded | Not run |
| TC-05 | Unsupported file extension | Clear validation error | To be recorded | Not run |
| TC-06 | Empty or unreadable file | Clear validation error | To be recorded | Not run |
| TC-07 | File exceeds 10 MB | HTTP 413 with clear message | To be recorded | Not run |
| TC-08 | Retrieve saved materials | Material list is returned | To be recorded | Not run |
| TC-09 | Delete a material | Material is removed | To be recorded | Not run |
| TC-10 | Restart with JSON storage | Previously saved materials remain | To be recorded | Not run |

## Evidence to attach
Add genuine screenshots of:
1. The upload interface.
2. A successful PDF upload and extracted text preview.
3. A successful DOCX or TXT upload.
4. Pasted text submission.
5. A validation error for an unsupported file.
6. The saved material ID and material list.
7. Firebase Firestore record, if Firebase is configured.

**Do not mark a test as Passed until you have run it and observed the expected result.**
