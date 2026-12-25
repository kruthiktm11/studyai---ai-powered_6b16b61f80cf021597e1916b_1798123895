import streamlit as st
from dotenv import load_dotenv
from studyai_quiz.generator import generate_quiz, fallback_quiz
from studyai_quiz.evaluator import grade_quiz
from studyai_quiz.storage import save_attempt, recent_attempts

load_dotenv()
st.set_page_config(page_title="StudyAI | Quiz & Assessment", page_icon="📝", layout="wide")
st.title("📝 StudyAI — AI Quiz Generation & Automated Assessment")
st.caption("Milestone 3: Generate practice quizzes from study material, submit answers, and review results.")

with st.sidebar:
    st.header("Quiz settings")
    n_questions = st.slider("Number of questions", 3, 15, 5)
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
    quiz_type = st.selectbox("Question type", ["Multiple choice", "True / False", "Mixed"])
    use_ai = st.checkbox("Use Groq AI when configured", value=True)
    st.divider()
    st.caption("Set GROQ_API_KEY in your .env file to enable AI-generated quizzes.")

tab_quiz, tab_history, tab_help = st.tabs(["Create quiz", "Attempt history", "Help"])

with tab_quiz:
    source = st.text_area(
        "Paste your study material",
        height=220,
        placeholder="Paste a lesson, notes, or a section of your study material here..."
    )
    if st.button("Generate quiz", type="primary", use_container_width=True):
        if len(source.strip()) < 80:
            st.error("Please enter at least 80 characters of study material.")
        else:
            with st.spinner("Preparing your quiz..."):
                try:
                    questions = generate_quiz(source, n_questions, difficulty, quiz_type) if use_ai else fallback_quiz(source, n_questions, difficulty, quiz_type)
                    st.session_state["quiz_questions"] = questions
                    st.session_state["quiz_source"] = source
                    st.session_state["quiz_settings"] = (difficulty, quiz_type)
                    st.session_state.pop("quiz_result", None)
                    st.success(f"Created {len(questions)} questions.")
                except Exception as exc:
                    st.error(f"Quiz generation failed: {exc}")
                    st.info("You can still create a local practice quiz by turning off the Groq AI option.")
    questions = st.session_state.get("quiz_questions", [])
    if questions:
        st.subheader("Your quiz")
        with st.form("quiz_submission"):
            answers = {}
            for i, q in enumerate(questions):
                st.markdown(f"**{i+1}. {q['question']}**")
                if q["type"] == "true_false":
                    options = ["True", "False"]
                else:
                    options = q["options"]
                answers[str(i)] = st.radio("Choose one answer", options, key=f"answer_{i}", index=None, label_visibility="collapsed")
                st.divider()
            submitted = st.form_submit_button("Submit answers and grade", type="primary", use_container_width=True)
        if submitted:
            result = grade_quiz(questions, answers)
            st.session_state["quiz_result"] = result
            save_attempt(result, st.session_state.get("quiz_settings", ("Medium", "Multiple choice"))[0])
    result = st.session_state.get("quiz_result")
    if result:
        st.subheader("Assessment result")
        c1, c2, c3 = st.columns(3)
        c1.metric("Score", f"{result['score']}%")
        c2.metric("Correct", f"{result['correct']} / {result['total']}")
        c3.metric("Status", "Passed" if result["passed"] else "Keep practicing")
        st.progress(result["score"] / 100)
        for item in result["details"]:
            with st.expander(f"{'✅' if item['is_correct'] else '❌'} Question {item['number']}"):
                st.write(item["question"])
                st.write(f"Your answer: {item['selected'] or 'Not answered'}")
                st.write(f"Correct answer: {item['correct_answer']}")
                st.write(f"Explanation: {item['explanation']}")

with tab_history:
    st.subheader("Recent quiz attempts")
    history = recent_attempts()
    if history:
        st.dataframe(history, use_container_width=True, hide_index=True)
    else:
        st.info("No quiz attempts saved yet.")

with tab_help:
    st.markdown("""
    **How to use**
    1. Paste study notes or lesson content in the Create quiz tab.
    2. Choose question count, difficulty, and question type.
    3. Generate a quiz and select one answer per question.
    4. Submit to receive an automatic score, answer key, and explanations.

    **AI setup**
    - Copy `.env.example` to `.env`.
    - Add your Groq API key to `GROQ_API_KEY`.
    - Keep `.env` private and never upload it.
    - If no API key is configured, turn off the AI option to use the built-in local question generator.
    """)
