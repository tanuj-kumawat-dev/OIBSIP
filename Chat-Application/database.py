# database.py
import sqlite3
import hashlib

DB_NAME = "chat.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room TEXT NOT NULL,
                username TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)

def hash_pw(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()

def register_user(user: str, pw: str) -> tuple[bool, str]:
    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute("INSERT INTO users VALUES (?, ?)", (user.strip(), hash_pw(pw)))
            return True, "Registration successful!"
    except sqlite3.IntegrityError:
        return False, "Username already taken."

def authenticate_user(user: str, pw: str) -> bool:
    with sqlite3.connect(DB_NAME) as conn:
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM users WHERE username = ? AND password_hash = ?", (user.strip(), hash_pw(pw)))
        return cur.fetchone() is not None

def save_msg(room: str, user: str, msg: str, ts: str):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("INSERT INTO messages (room, username, message, timestamp) VALUES (?, ?, ?, ?)", (room, user, msg, ts))

def get_history(room: str) -> list:
    with sqlite3.connect(DB_NAME) as conn:
        cur = conn.cursor()
        cur.execute("SELECT timestamp, username, message FROM messages WHERE room = ? ORDER BY id ASC LIMIT 50", (room,))
        return cur.fetchall()

if __name__ == "__main__":
    init_db()
    print("Database initialized.")