# Milestone 3 Deliverable — AI Quiz Generation and Automated Assessment

## Objective
Provide a quiz and assessment workflow that converts supplied study material into practice questions and evaluates learner responses.

## Functional components
1. Study material input.
2. AI quiz generation through the Groq API.
3. Quiz configuration for number and difficulty of questions.
4. Multiple-choice and true/false question support.
5. Automated answer evaluation.
6. Score percentage and pass/fail result.
7. Correct-answer review with explanations.
8. Persistent attempt history using SQLite.

## Acceptance checklist
- [ ] App starts with `streamlit run app.py`.
- [ ] Groq key is configured locally in `.env`.
- [ ] Quiz can be generated from study material.
- [ ] Learner can submit answers.
- [ ] Score and per-question feedback are displayed.
- [ ] Attempt is saved in SQLite.
- [ ] Unit tests pass.

## Security
API credentials are loaded from environment variables. `.env` is excluded from version control and is not included in this ZIP.
