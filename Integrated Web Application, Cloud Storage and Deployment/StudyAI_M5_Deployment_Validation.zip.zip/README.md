# StudyAI — M5 Deployment, Testing and Final Validation

This package addresses the five M5 tasks shown in the project milestone screenshot. It is a runnable Flask implementation of the StudyAI study-planning and performance-tracking workflow, with deployment configuration, tests, and a demonstration checklist.

## Included
- Flask backend with health endpoint and JSON APIs.
- Responsive frontend for schedule generation, quiz-result entry, and analytics.
- SQLite persistence for topics and quiz results.
- Input validation, duplicate handling, 404/500 error responses, and database health checks.
- Automated pytest suite.
- Dockerfile, Gunicorn Procfile, and Render deployment blueprint.

## Run locally
Use Python 3.10+.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. The health endpoint is http://127.0.0.1:5000/health.

## Run automated tests
```bash
pytest -q
```
The test suite checks health, topic creation and duplicate handling, schedule generation and validation, quiz storage, and analytics aggregation. Run it after installing the requirements.

## Deployment
### Docker
```bash
docker build -t studyai-m5 .
docker run --rm -p 5000:5000 -v studyai-data:/app/data studyai-m5
```
### Render
Push this folder to a Git repository and create a new Web Service using `render.yaml`. The configured health-check path is `/health`.

**Persistent storage note:** SQLite writes to `data/studyai.db` by default. For a hosted platform, attach a persistent disk and set `DATABASE_PATH` to a path on that disk. An ephemeral container filesystem may be reset during redeployment.

## API quick reference
- `GET /health` — service and database health.
- `GET /api/topics` — list topics.
- `POST /api/topics` — add topic: `{"name":"DBMS","confidence":2}`.
- `POST /api/schedule` — generate plan: `{"topics":["DBMS","Networks"],"days":7,"weak_topics":["DBMS"]}`.
- `POST /api/quiz-results` — save quiz: `{"topic":"DBMS","correct":8,"total":10}`.
- `GET /api/analytics` — aggregated quiz analytics.

## M5 task mapping
| Task | Package evidence |
|---|---|
| 5.1 Prepare Application for Deployment | requirements, production Gunicorn command, environment example, Dockerfile, Procfile |
| 5.2 Run and Expose Frontend and Backend Services | Flask server, responsive frontend, health endpoint, API routes |
| 5.3 Functional and Integration Testing | pytest tests for endpoints, persistence, validation, schedule and analytics |
| 5.4 Validate Storage, Responsiveness and Error Handling | SQLite schema/constraints, mobile CSS breakpoint, API validation, error handlers |
| 5.5 Final Validation and Project Demonstration | demo checklist and validation report templates below |

## Important
This is a self-contained M5-ready StudyAI implementation based on the StudyAI features and framework described in the preceding deliverable conversation. If your actual Deliverable 4 source code differs, merge these deployment/testing assets into that source before replacing your existing project submission. Do not claim hosted deployment or test execution until you have performed those steps in your own environment.
