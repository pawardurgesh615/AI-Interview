
import sqlite3
import hashlib
import secrets
import hmac
import math

DATABASE_NAME = "interviews.db"
HASH_ITERATIONS = 600000


# ==================================
# DATABASE CONNECTION
# ==================================

def get_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ==================================
# VALIDATION
# ==================================

def validate_text(value, field_name, max_length=10000):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} cannot be empty.")

    if len(value) > max_length:
        raise ValueError(
            f"{field_name} cannot exceed {max_length} characters."
        )

    return value.strip()


def validate_id(value, field_name):
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"Invalid {field_name}.")

    return value


def validate_score(score, field_name="Score"):
    if isinstance(score, bool):
        raise ValueError(f"{field_name} must be between 0 and 10.")

    try:
        score = float(score)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a valid number.")

    if not math.isfinite(score) or not 0 <= score <= 10:
        raise ValueError(f"{field_name} must be between 0 and 10.")

    return score


# ==================================
# DATABASE SETUP
# ==================================

def create_tables():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                total_questions INTEGER,
                average_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        cursor.execute("PRAGMA table_info(interviews)")
        columns = [column[1] for column in cursor.fetchall()]

        if "user_id" not in columns:
            cursor.execute(
                "ALTER TABLE interviews ADD COLUMN user_id INTEGER"
            )

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interview_id INTEGER,
                question TEXT NOT NULL,
                answer TEXT,
                feedback TEXT,
                score REAL,
                FOREIGN KEY (interview_id)
                    REFERENCES interviews(id)
            )
        """)

        conn.commit()

    except sqlite3.Error:
        conn.rollback()
        raise

    finally:
        conn.close()


# ==================================
# PASSWORD SECURITY
# ==================================

def hash_password(password, salt):
    if not isinstance(password, str):
        raise ValueError("Password must be text.")

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        HASH_ITERATIONS
    ).hex()


# ==================================
# USER AUTHENTICATION
# ==================================

def create_user(username, password):
    username = validate_text(username, "Username", 50)

    if len(username) < 3:
        raise ValueError(
            "Username must contain at least 3 characters."
        )

    if not isinstance(password, str) or len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters."
        )

    if len(password) > 1024:
        raise ValueError("Password is too long.")

    salt = secrets.token_bytes(16).hex()
    password_hash = hash_password(password, salt)

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users (username, password_hash, salt)
            VALUES (?, ?, ?)
        """, (username, password_hash, salt))

        user_id = cursor.lastrowid

        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]

        if user_count == 1:
            cursor.execute("""
                UPDATE interviews
                SET user_id = ?
                WHERE user_id IS NULL
            """, (user_id,))

        conn.commit()
        return user_id

    except sqlite3.IntegrityError as error:
        conn.rollback()

        if "username" in str(error).lower() or "unique" in str(error).lower():
            raise ValueError(
                "This username is already registered."
            ) from error

        raise RuntimeError(
            "Could not create account due to a database constraint."
        ) from error

    except sqlite3.Error as error:
        conn.rollback()
        raise RuntimeError("Database operation failed.") from error

    finally:
        conn.close()


def authenticate_user(username, password):
    if not isinstance(username, str) or not isinstance(password, str):
        return None

    conn = get_connection()

    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, username, password_hash, salt
            FROM users
            WHERE username = ?
        """, (username.strip(),))

        user = cursor.fetchone()

        if user is None:
            return None

        entered_hash = hash_password(password, user["salt"])

        if hmac.compare_digest(
            entered_hash,
            user["password_hash"]
        ):
            return {
                "id": user["id"],
                "username": user["username"]
            }

        return None

    finally:
        conn.close()


# ==================================
# INTERVIEW FUNCTIONS
# ==================================

def save_interview(domain, difficulty, total_questions, user_id):
    domain = validate_text(domain, "Domain", 50)
    difficulty = validate_text(difficulty, "Difficulty", 30)
    user_id = validate_id(user_id, "User ID")

    if (
        isinstance(total_questions, bool)
        or not isinstance(total_questions, int)
        or not 1 <= total_questions <= 100
    ):
        raise ValueError("Invalid number of questions.")

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE id = ?",
            (user_id,)
        )

        if cursor.fetchone() is None:
            raise ValueError("User account not found.")

        cursor.execute("""
            INSERT INTO interviews
            (domain, difficulty, total_questions, user_id)
            VALUES (?, ?, ?, ?)
        """, (domain, difficulty, total_questions, user_id))

        interview_id = cursor.lastrowid
        conn.commit()

        return interview_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def save_response(
    interview_id, question, answer, feedback, score, user_id
):
    interview_id = validate_id(interview_id, "Interview ID")
    user_id = validate_id(user_id, "User ID")

    question = validate_text(question, "Question")
    answer = validate_text(answer, "Answer")
    feedback = validate_text(feedback, "Feedback")
    score = validate_score(score)

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO responses
            (interview_id, question, answer, feedback, score)
            SELECT ?, ?, ?, ?, ?
            WHERE EXISTS (
                SELECT 1 FROM interviews
                WHERE id = ? AND user_id = ?
            )
        """, (
            interview_id, question, answer, feedback, score,
            interview_id, user_id
        ))

        if cursor.rowcount == 0:
            raise ValueError(
                "Interview not found for this user."
            )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def update_interview_score(interview_id, average_score, user_id):
    interview_id = validate_id(interview_id, "Interview ID")
    user_id = validate_id(user_id, "User ID")
    average_score = validate_score(average_score, "Average score")

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE interviews
            SET average_score = ?
            WHERE id = ? AND user_id = ?
        """, (average_score, interview_id, user_id))

        if cursor.rowcount == 0:
            raise ValueError(
                "Interview not found for this user."
            )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_all_interviews(user_id):
    user_id = validate_id(user_id, "User ID")
    conn = get_connection()

    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM interviews
            WHERE user_id = ?
            ORDER BY created_at DESC, id DESC
        """, (user_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        conn.close()


def get_interview_responses(interview_id, user_id):
    interview_id = validate_id(interview_id, "Interview ID")
    user_id = validate_id(user_id, "User ID")

    conn = get_connection()

    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT responses.*
            FROM responses
            JOIN interviews
                ON responses.interview_id = interviews.id
            WHERE responses.interview_id = ?
              AND interviews.user_id = ?
            ORDER BY responses.id ASC
        """, (interview_id, user_id))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        conn.close()


# ==================================
# PERFORMANCE ANALYTICS
# ==================================

def get_overall_statistics(user_id):
    user_id = validate_id(user_id, "User ID")
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                COUNT(average_score),
                AVG(average_score),
                MAX(average_score)
            FROM interviews
            WHERE user_id = ?
        """, (user_id,))

        result = cursor.fetchone()

        return {
            "completed_interviews": result[0],
            "overall_average": result[1] or 0,
            "best_score": result[2] or 0
        }

    finally:
        conn.close()


def get_domain_performance(user_id):
    user_id = validate_id(user_id, "User ID")
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                domain,
                AVG(average_score),
                COUNT(average_score)
            FROM interviews
            WHERE average_score IS NOT NULL
              AND user_id = ?
            GROUP BY domain
            ORDER BY AVG(average_score) DESC
        """, (user_id,))

        results = cursor.fetchall()

        return [
            {
                "domain": row[0],
                "average_score": row[1],
                "interviews": row[2]
            }
            for row in results
        ]

    finally:
        conn.close()


def get_score_trend(user_id):
    user_id = validate_id(user_id, "User ID")
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                id,
                domain,
                average_score,
                created_at
            FROM interviews
            WHERE average_score IS NOT NULL
              AND user_id = ?
            ORDER BY id ASC
        """, (user_id,))

        results = cursor.fetchall()

        return [
            {
                "id": row[0],
                "domain": row[1],
                "average_score": row[2],
                "created_at": row[3]
            }
            for row in results
        ]

    finally:
        conn.close()
