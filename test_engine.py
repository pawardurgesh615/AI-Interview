
import tomllib
from google import genai

with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = genai.Client(
    api_key=secrets["GEMINI_API_KEY"]
)

question = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Generate one beginner-level Java interview question. Do not give its answer."
)

print("\nINTERVIEW QUESTION:")
print(question.text)

answer = input("\nEnter your answer: ")

evaluation = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=f"""
    Evaluate this Java interview answer out of 10.

    Question: {question.text}
    Answer: {answer}

    Explain mistakes and give an improved answer.
    """
)

print("\nAI EVALUATION:")
print(evaluation.text)
