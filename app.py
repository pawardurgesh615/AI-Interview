
import streamlit as st
import re
import pandas as pd

from ai_engine import generate_question, evaluate_answer

from database import (
    create_tables,
    create_user,
    authenticate_user,
    save_interview,
    save_response,
    update_interview_score,
    get_all_interviews,
    get_interview_responses,
    get_overall_statistics,
    get_domain_performance,
    get_score_trend
)


# ==================================
# PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="AI Interviewer",
    page_icon="🎯",
    layout="wide"
)

create_tables()


# ==================================
# CUSTOM DESIGN
# ==================================

# def apply_custom_styles():

#     st.markdown("""
#     <style>

#     .stApp {
#         background-color: #f6f8fc;
#     }

#     .main .block-container {
#         padding-top: 2rem;
#         padding-bottom: 3rem;
#         max-width: 1200px;
#     }

#     h1, h2, h3 {
#         color: #172554;
#     }

#     [data-testid="stSidebar"] {
#         background-color: #eef2ff;
#     }

#     [data-testid="stMetric"] {
#         background-color: white;
#         padding: 18px;
#         border-radius: 12px;
#         border: 1px solid #e2e8f0;
#     }

#     div.stButton > button {
#         border-radius: 9px;
#         font-weight: 600;
#         min-height: 42px;
#     }

#     div[data-testid="stForm"] {
#         background-color: white;
#         padding: 22px;
#         border-radius: 14px;
#         border: 1px solid #e2e8f0;
#     }

#     [data-testid="stProgressBar"] {
#         height: 12px;
#     }

#     .hero {
#         background: linear-gradient(120deg, #1e3a8a, #4338ca);
#         color: white;
#         padding: 28px;
#         border-radius: 16px;
#         margin-bottom: 24px;
#     }

#     .hero h2 {
#         color: white;
#         margin-bottom: 8px;
#     }

#     .hero p {
#         color: #e0e7ff;
#         margin-bottom: 0;
#     }

#     .small-note {
#         color: #64748b;
#         font-size: 14px;
#     }
#     /* Login page text visibility */
# [data-testid="stAppViewContainer"] p,
# [data-testid="stAppViewContainer"] label,
# [data-testid="stAppViewContainer"] h1,
# [data-testid="stAppViewContainer"] h2,
# [data-testid="stAppViewContainer"] h3,
# [data-testid="stAppViewContainer"] span,
# [data-testid="stMarkdownContainer"] {
#     color: #202124 !important;
# }

# /* Input fields */
# .stTextInput label {
#     color: #202124 !important;
#     font-weight: 600 !important;
# }

# .stTextInput input {
#     background-color: #ffffff !important;
#     color: #202124 !important;
#     border: 1px solid #b8c1cc !important;
# }

# /* Login and Sign Up options */
# .stRadio label,
# .stRadio p {
#     color: #202124 !important;
# }

# /* Form headings */
# [data-testid="stForm"] h1,
# [data-testid="stForm"] h2,
# [data-testid="stForm"] h3 {
#     color: #172554 !important;
# }

#     </style>
#     """, unsafe_allow_html=True)


# apply_custom_styles()


# ==================================
# SESSION STATE
# ==================================

MAX_HISTORY = 10

defaults = {
    "user": None,
    "started": False,
    "question": "",
    "question_number": 1,
    "total_questions": 3,
    "scores": [],
    "feedback": None,
    "question_history": {},
    "interview_count": 0,
    "interview_id": None,
    "page": "New Interview"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================
# AUTHENTICATION
# ==================================

def show_authentication():

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.markdown("""
        <div class="hero">
            <h2>🎯 AI Interviewer</h2>
            <p>Practice smarter. Improve faster. Get interview-ready.</p>
        </div>
        """, unsafe_allow_html=True)

        auth_choice = st.radio(
            "Choose an option",
            ["Login", "Sign Up"],
            horizontal=True,
            key="auth_choice"
        )

        if auth_choice == "Login":

            with st.form("login_form"):

                st.subheader("Welcome Back")

                username = st.text_input("Username")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

                if submitted:

                    if not username.strip() or not password:
                        st.warning("Please enter your username and password.")

                    else:

                        user = authenticate_user(username, password)

                        if user:
                            st.session_state.user = user
                            st.session_state.question_history = {}
                            st.session_state.page = "New Interview"
                            st.rerun()

                        else:
                            st.error("Invalid username or password.")

            st.caption(
                "Don't have an account? Select Sign Up above."
            )

        else:

            with st.form("signup_form"):

                st.subheader("Create Your Account")

                username = st.text_input("Choose a username")

                password = st.text_input(
                    "Create password",
                    type="password"
                )

                confirm_password = st.text_input(
                    "Confirm password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if submitted:

                    if not username.strip() or not password:
                        st.warning("Please fill in all fields.")

                    elif password != confirm_password:
                        st.error("Passwords do not match.")

                    else:

                        try:
                            create_user(username, password)

                            st.success(
                                "Account created! Please login."
                            )

                        except ValueError as error:
                            st.error(str(error))


# ==================================
# QUESTION HISTORY
# ==================================

def get_history(domain, difficulty):

    key = f"{domain}_{difficulty}"

    return st.session_state.question_history.get(key, [])


def save_question_history(domain, difficulty, question):

    key = f"{domain}_{difficulty}"

    if key not in st.session_state.question_history:
        st.session_state.question_history[key] = []

    history = st.session_state.question_history[key]

    history.append(question)

    st.session_state.question_history[key] = history[-MAX_HISTORY:]


def get_question(domain, difficulty):

    history = get_history(domain, difficulty)

    with st.spinner("🤖 Generating your interview question..."):

        question = generate_question(
            domain,
            difficulty,
            history
        )

    save_question_history(domain, difficulty, question)

    return question


# ==================================
# SCORE EXTRACTION
# ==================================

def extract_score(feedback):

    patterns = [
        r"\*{0,2}\s*Score\s*:\s*\*{0,2}\s*(\d+(?:\.\d+)?)\s*/\s*10",
        r"\*{0,2}\s*Score\s*:\s*\*{0,2}\s*(\d+(?:\.\d+)?)\s*(?:out of 10)",
        r"\bSCORE\s*=\s*(\d+(?:\.\d+)?)"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            feedback,
            re.IGNORECASE
        )

        if match:

            score = float(match.group(1))

            if 0 <= score <= 10:
                return score

    return None


# ==================================
# MAIN APPLICATION
# ==================================

if st.session_state.user is None:

    show_authentication()

else:

    user_id = st.session_state.user["id"]
    username = st.session_state.user["username"]

    # ==================================
    # SIDEBAR
    # ==================================

    with st.sidebar:

        st.title("🎯 AI Interviewer")

        st.caption(f"Welcome, {username}!")

        st.divider()

        page = st.radio(
            "Navigation",
            [
                "New Interview",
                "Interview History",
                "Performance Analytics"
            ],
            key="navigation"
        )

        st.session_state.page = page

        st.divider()

        st.caption("Your learning journey starts here.")

        if st.button("Logout", use_container_width=True):

            for key in list(st.session_state.keys()):
                del st.session_state[key]

            st.rerun()

    # ==================================
    # DASHBOARD HEADER
    # ==================================

    st.markdown("""
    <div class="hero">
        <h2>Welcome to Your Interview Dashboard 👋</h2>
        <p>Build confidence through consistent interview practice.</p>
    </div>
    """, unsafe_allow_html=True)

    # ==================================
    # PAGE 1: NEW INTERVIEW
    # ==================================

    if st.session_state.page == "New Interview":

        st.header("🚀 New Interview")

        if not st.session_state.started:

            st.write(
                "Choose your interview preferences to get started."
            )

            col1, col2 = st.columns(2)

            with col1:

                domain = st.selectbox(
                    "Select Domain",
                    ["Java", "Python", "DSA", "DBMS", "OS", "HR"]
                )

            with col2:

                difficulty = st.selectbox(
                    "Select Difficulty",
                    ["Beginner", "Intermediate", "Advanced"]
                )

            total = st.slider(
                "Number of Questions",
                3, 10, 3
            )

            st.caption(
                "Each answer will be evaluated by AI with a score out of 10."
            )

            if st.button(
                "Start Interview 🚀",
                use_container_width=True
            ):

                try:

                    question = get_question(
                        domain,
                        difficulty
                    )

                    interview_id = save_interview(
                        domain,
                        difficulty,
                        total,
                        user_id
                    )

                    st.session_state.interview_count += 1
                    st.session_state.interview_id = interview_id
                    st.session_state.domain = domain
                    st.session_state.difficulty = difficulty
                    st.session_state.total_questions = total
                    st.session_state.question_number = 1
                    st.session_state.scores = []
                    st.session_state.feedback = None
                    st.session_state.question = question
                    st.session_state.started = True

                    st.rerun()

                except Exception as error:
                    st.error(f"Error: {error}")

        # ==================================
        # ACTIVE INTERVIEW
        # ==================================

        if st.session_state.started:

            current = st.session_state.question_number
            total = st.session_state.total_questions

            st.divider()

            col1, col2 = st.columns(2)

            col1.metric(
                "Current Question",
                f"{current}/{total}"
            )

            col2.metric(
                "Domain",
                st.session_state.domain
            )

            progress = current / total

            st.progress(
                progress,
                text=f"Interview Progress: {int(progress * 100)}%"
            )

            st.subheader(f"Question {current}")

            st.info(st.session_state.question)

            if st.session_state.feedback is None:

                answer = st.text_area(
                    "✍️ Write your answer",
                    height=180,
                    placeholder="Type your answer here...",
                    key=(
                        f"answer_{st.session_state.interview_count}_"
                        f"{current}"
                    )
                )

                if st.button(
                    "Submit Answer",
                    use_container_width=True
                ):

                    if not answer.strip():

                        st.warning("Please enter your answer.")

                    else:

                        try:

                            with st.spinner(
                                "🤖 AI is evaluating your answer..."
                            ):

                                feedback = evaluate_answer(
                                    st.session_state.domain,
                                    st.session_state.question,
                                    answer
                                )

                            score = extract_score(feedback)

                            if score is None:

                                st.error(
                                    "Could not extract score. "
                                    "Please check Gemini feedback."
                                )

                            else:

                                save_response(
                                    st.session_state.interview_id,
                                    st.session_state.question,
                                    answer,
                                    feedback,
                                    score,
                                    user_id
                                )

                                st.session_state.scores.append(score)
                                st.session_state.feedback = feedback

                                if current == total:

                                    average = (
                                        sum(st.session_state.scores)
                                        / len(st.session_state.scores)
                                    )

                                    update_interview_score(
                                        st.session_state.interview_id,
                                        average,
                                        user_id
                                    )

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Evaluation error: {error}"
                            )

            # ==================================
            # AI FEEDBACK
            # ==================================

            if st.session_state.feedback is not None:

                st.divider()

                st.subheader("📋 AI Evaluation")

                st.markdown(
                    st.session_state.feedback
                )

                if current < total:

                    if st.button(
                        "Next Question ➜",
                        use_container_width=True
                    ):

                        try:

                            next_question = get_question(
                                st.session_state.domain,
                                st.session_state.difficulty
                            )

                            st.session_state.question = next_question
                            st.session_state.question_number += 1
                            st.session_state.feedback = None

                            st.rerun()

                        except Exception as error:

                            st.error(f"Error: {error}")

                else:

                    st.success("🎉 Interview Completed!")

                    average = (
                        sum(st.session_state.scores)
                        / len(st.session_state.scores)
                    )

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Final Average Score",
                        f"{average:.1f}/10"
                    )

                    col2.metric(
                        "Questions Completed",
                        f"{len(st.session_state.scores)}/{total}"
                    )

                    if st.button(
                        "Start New Interview",
                        use_container_width=True
                    ):

                        st.session_state.started = False
                        st.session_state.question = ""
                        st.session_state.feedback = None
                        st.session_state.scores = []
                        st.session_state.question_number = 1
                        st.session_state.interview_id = None

                        st.rerun()

    # ==================================
    # PAGE 2: INTERVIEW HISTORY
    # ==================================

    elif st.session_state.page == "Interview History":

        st.header("📚 Interview History")

        interviews = get_all_interviews(user_id)

        if not interviews:

            st.info("No previous interviews found. Start your first interview!")

        else:

            completed = [
                interview for interview in interviews
                if interview["average_score"] is not None
            ]

            col1, col2 = st.columns(2)

            col1.metric(
                "Total Interviews",
                len(interviews)
            )

            col2.metric(
                "Completed Interviews",
                len(completed)
            )

            st.divider()

            for interview in interviews:

                score = interview["average_score"]

                score_display = (
                    f"{score:.1f}/10"
                    if score is not None
                    else "Pending"
                )

                with st.expander(
                    f"#{interview['id']} | "
                    f"{interview['domain']} | "
                    f"{interview['difficulty']} | "
                    f"{score_display}"
                ):

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Domain",
                        interview["domain"]
                    )

                    col2.metric(
                        "Difficulty",
                        interview["difficulty"]
                    )

                    col3.metric(
                        "Average Score",
                        score_display
                    )

                    st.caption(
                        f"Date: {interview['created_at']}"
                    )

                    responses = get_interview_responses(
                        interview["id"],
                        user_id
                    )

                    st.write(
                        f"Questions answered: "
                        f"{len(responses)}/{interview['total_questions']}"
                    )

                    for index, response in enumerate(
                        responses,
                        start=1
                    ):

                        st.markdown(f"### Question {index}")

                        st.write(response["question"])

                        st.markdown("**Your Answer:**")

                        st.write(
                            response["answer"] or "No answer recorded."
                        )

                        if response["score"] is not None:

                            st.metric(
                                "Your Score",
                                f"{response['score']:.1f}/10"
                            )

                        with st.expander("View AI Feedback"):

                            st.markdown(
                                response["feedback"]
                                or "No feedback available."
                            )

                        st.divider()

    # ==================================
    # PAGE 3: PERFORMANCE ANALYTICS
    # ==================================

    elif st.session_state.page == "Performance Analytics":

        st.header("📊 Performance Analytics")

        stats = get_overall_statistics(user_id)
        domain_data = get_domain_performance(user_id)
        trend_data = get_score_trend(user_id)

        if stats["completed_interviews"] == 0:

            st.info(
                "Complete at least one interview to view your analytics."
            )

        else:

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Completed Interviews",
                stats["completed_interviews"]
            )

            col2.metric(
                "Overall Average",
                f"{stats['overall_average']:.1f}/10"
            )

            col3.metric(
                "Best Score",
                f"{stats['best_score']:.1f}/10"
            )

            st.divider()

            st.subheader("📈 Interview Score Progress")

            if trend_data:

                trend_df = pd.DataFrame(trend_data)

                trend_df["Interview"] = trend_df["id"].apply(
                    lambda x: f"Interview {x}"
                )

                trend_df = trend_df.rename(
                    columns={
                        "average_score": "Average Score"
                    }
                )

                st.line_chart(
                    trend_df,
                    x="Interview",
                    y="Average Score"
                )

            st.divider()

            st.subheader("📊 Domain-wise Performance")

            if domain_data:

                domain_df = pd.DataFrame(domain_data)

                domain_df = domain_df.rename(
                    columns={
                        "domain": "Domain",
                        "average_score": "Average Score"
                    }
                )

                st.bar_chart(
                    domain_df,
                    x="Domain",
                    y="Average Score"
                )

                st.dataframe(
                    domain_df,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No domain performance data available.")

            st.divider()

            st.subheader("📋 Score History")

            history_df = pd.DataFrame(trend_data)

            history_df = history_df.rename(
                columns={
                    "id": "Interview ID",
                    "domain": "Domain",
                    "average_score": "Average Score",
                    "created_at": "Date"
                }
            )

            st.dataframe(
                history_df,
                use_container_width=True,
                hide_index=True
            )
