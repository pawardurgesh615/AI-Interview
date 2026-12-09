
from google import genai
import streamlit as st
import re


MODEL = "gemini-3.5-flash-lite"


def get_client():
    """Create Gemini client safely."""

    api_key = st.secrets.get("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "Gemini API key is missing. "
            "Check your .streamlit/secrets.toml file."
        )

    return genai.Client(api_key=api_key)


def validate_input(value, field_name, max_length=10000):
    """Validate user and application inputs."""

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} cannot be empty.")

    if len(value) > max_length:
        raise ValueError(
            f"{field_name} exceeds the maximum allowed length."
        )


def generate_content(prompt):
    """Send a request to Gemini with error handling."""

    try:
        client = get_client()

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return response.text.strip()

    except RuntimeError:
        raise

    except Exception as error:
        raise RuntimeError(
            "Unable to connect to Gemini. "
            "Check your internet connection, API key, "
            "and API availability, then try again."
        ) from error


def normalize_question(question):
    return re.sub(
        r"\W+", " ", question.lower()
    ).strip()


def generate_question(domain, difficulty, previous_questions=None):

    validate_input(domain, "Domain", 100)
    validate_input(difficulty, "Difficulty", 50)

    previous_questions = previous_questions or []

    previous = "\n".join(
        f"- {q}" for q in previous_questions
    )

    prompt = f"""
    You are an experienced technical interviewer.

    Generate exactly ONE interview question.

    Domain: {domain}
    Difficulty: {difficulty}

    Previously asked questions:
    {previous if previous else "No previous questions."}

    Instructions:
    1. Never repeat previous questions.
    2. Test a different concept each time.
    3. Avoid similar questions.
    4. Match the selected difficulty.
    5. Ask practical interview questions.
    6. Return only the question.
    7. Do not provide its answer.
    """

    previous_normalized = {
        normalize_question(q) for q in previous_questions
    }

    for attempt in range(3):

        question = generate_content(prompt)
        normalized = normalize_question(question)

        if normalized and normalized not in previous_normalized:
            return question

        prompt += """
        Generate a completely different question.
        """

    raise RuntimeError(
        "Could not generate a unique question. Please try again."
    )


def evaluate_answer(domain, question, answer):

    validate_input(domain, "Domain", 100)
    validate_input(question, "Question", 2000)
    validate_input(answer, "Answer", 10000)

    prompt = f"""
    Act as a professional technical interviewer.

    Domain: {domain}

    Interview Question:
    {question}

    Candidate Answer:
    {answer}

    Evaluate the candidate's answer.

    IMPORTANT:
    Your first line MUST follow this exact format:
    SCORE: 7.5/10

    Replace 7.5 with the actual score.
    Use a number between 0 and 10.

    Then follow this format:

    ### 1. What You Did Well
    Explain correct points.

    ### 2. Mistakes and Missing Concepts
    Identify mistakes and missing information.

    ### 3. Areas for Improvement
    Explain how to improve.

    ### 4. Improved Answer
    Give a technically correct interview-ready answer.

    ### 5. Interview Tip
    Give one useful interview tip.

    Rules:
    - Be fair and constructive.
    - Use simple English.
    - Do not give full marks for incomplete answers.
    - Evaluate technical correctness and completeness.
    """

    return generate_content(prompt)
