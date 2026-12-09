<div align="center">

# 🎤 AI Interviewer

**Practice interviews. Get instant AI feedback. Track your growth.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

</div>

---

## ✨ Overview

**AI Interviewer** is a web-based mock interview application. Sharpen your interview skills by answering AI-generated questions, then receive scores and detailed feedback powered by Google Gemini. Every session is saved so you can review your answers and watch your performance improve over time.

---

## 🚀 Key Features

| | Feature | Description |
|:-:|---|---|
| 🔐 | **User Authentication** | Secure login, registration, and logout system |
| 🛡️ | **Data Isolation** | Each user can only view their own interview records and analytics |
| 🤖 | **AI-Powered Interviews** | Dynamically generated questions and answer evaluation with Gemini |
| 📜 | **Interview History** | Review every question, your answer, score, and AI feedback |
| 📊 | **Performance Analytics** | Visual dashboard tracking average scores and overall improvement |
| 💾 | **Database Backup** | Built-in script to back up your local SQLite database |

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| 🎨 **Frontend / UI** | Streamlit |
| ⚙️ **Backend / Logic** | Python |
| 🧠 **AI Engine** | Google Gemini API |
| 🗄️ **Database** | SQLite |

---

## 📁 Project Structure

```text
AI-Interview/
├── 📄 app.py               # Main Streamlit application
├── 🧠 ai_engine.py         # Gemini question generation & answer evaluation
├── 🗃️ database.py          # SQLite database setup and queries
├── 💾 backup_database.py   # Utility script for database backups
├── 📦 requirements.txt     # Python dependencies
└── 🧪 tests/
    ├── test_auth.py        # Authentication tests
    ├── test_database.py    # Database tests
    ├── test_engine.py      # AI engine tests
    └── test_gemini.py      # Gemini API connection test
```

> **Note:** The tree above groups the test files under `tests/` for clarity. If your test files live in the project root, simply adjust the paths accordingly.

---

## ⚡ Getting Started

### 1️⃣ Clone the repository

```bash
git clone https://github.com/<your-username>/AI-Interview.git
cd AI-Interview
```

### 2️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 3️⃣ Configure your Gemini API key

Get a key from [Google AI Studio](https://aistudio.google.com/app/apikey), then set it as an environment variable:

```bash
# macOS / Linux
export GEMINI_API_KEY="your_api_key_here"

# Windows (PowerShell)
$env:GEMINI_API_KEY="your_api_key_here"
```

### 4️⃣ Run the app

```bash
streamlit run app.py
```

Then open the URL shown in your terminal (usually `http://localhost:8501`).

---

## 🧪 Running Tests

```bash
python test_auth.py
python test_database.py
python test_engine.py
python test_gemini.py
```

> `test_gemini.py` makes a live call to the Gemini API, so make sure your `GEMINI_API_KEY` is set first.

---

## 💾 Backing Up Your Data

```bash
python backup_database.py
```

---

## 🛣️ Roadmap

- [ ] Export interview history to CSV / PDF
- [ ] Support for custom job roles and difficulty levels
- [ ] Voice-based answers with speech-to-text
- [ ] Richer analytics charts and trend lines

---

## 🤝 Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---

<div align="center">

Made with ❤️ using Python, Streamlit, and Google Gemini

</div>
