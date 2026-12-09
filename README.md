# AI-Interview
# AI Interviewer

A web-based mock interview application built with **Python**, **Streamlit**, and the **Google Gemini API**. It allows users to practice interviews, get AI-generated scores and feedback, and track their progress over time.

## Key Features

- **User Authentication:** Secure login, registration, and logout system.
- **User Data Isolation:** Each user can only view their own interview records and analytics.
- **AI-Powered Interviews:** Dynamically generates interview questions and evaluates answers with scores and detailed feedback using Gemini.
- **Interview History:** Review past interviews, including every question, your answer, score, and AI feedback.
- **Performance Analytics:** Visual dashboard to track average scores and overall improvement.
- **Database Backup:** Includes a script to back up your local SQLite database.

## Tech Stack

- **Frontend / UI:** Streamlit
- **Backend / Logic:** Python
- **AI Engine:** Google Gemini API
- **Database:** SQLite

## Project Structure

```text
AI-Interview/
├── app.py               # Main Streamlit application
├── ai_engine.py         # Gemini AI question generation & answer evaluation
├── database.py          # SQLite database setup and queries
├── backup_database.py   # Utility script for database backups
├── requirements.txt     # Python dependencies
├── test_auth.py         # Authentication tests
├── test_database.py     # Database tests
├── test_engine.py       # AI engine tests
└── test_gemini.py       # Gemini API connection test
