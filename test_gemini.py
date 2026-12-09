
from google import genai
import tomllib
import time

# Load API key
with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = genai.Client(
    api_key=secrets["GEMINI_API_KEY"]
)

# Test Gemini
for attempt in range(3):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents="Act as a Java interviewer. Ask me one beginner-level Java question."
        )

        print("\nAI Interviewer:")
        print(response.text)
        break

    except Exception as error:
        print(f"Attempt {attempt + 1} failed: {error}")

        if attempt < 2:
            print("Retrying in 5 seconds...")
            time.sleep(5)
