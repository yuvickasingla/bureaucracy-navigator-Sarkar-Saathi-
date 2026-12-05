import json
import os
import hashlib
import uuid
from datetime import datetime

USERS_FILE = "users.json"
SESSIONS_FILE = "sessions.json"

# ── Helpers ──────────────────────────────────────────────────────
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def load_users() -> dict:
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users: dict):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

def load_sessions() -> dict:
    if not os.path.exists(SESSIONS_FILE):
        return {}
    with open(SESSIONS_FILE, "r") as f:
        return json.load(f)

def save_sessions(sessions: dict):
    with open(SESSIONS_FILE, "w") as f:
        json.dump(sessions, f, indent=2)

# ── Auth Functions ────────────────────────────────────────────────
def signup(name: str, email: str, password: str, state: str) -> dict:
    users = load_users()
    email = email.lower().strip()

    if email in users:
        return {"success": False, "message": "Email already registered. Please login."}

    if len(password) < 6:
        return {"success": False, "message": "Password must be at least 6 characters."}

    user_id = str(uuid.uuid4())[:8]
    users[email] = {
        "user_id":    user_id,
        "name":       name.strip(),
        "email":      email,
        "password":   hash_password(password),
        "state":      state,
        "created_at": datetime.now().strftime("%d %b %Y"),
        "searches":   [],
        "chat_history": {}
    }
    save_users(users)
    return {"success": True, "message": "Account created!", "user": users[email]}

def login(email: str, password: str) -> dict:
    users = load_users()
    email = email.lower().strip()

    if email not in users:
        return {"success": False, "message": "Email not found. Please sign up."}

    if users[email]["password"] != hash_password(password):
        return {"success": False, "message": "Incorrect password. Try again."}

    return {"success": True, "message": "Login successful!", "user": users[email]}

def save_search_history(email: str, search: dict):
    """Save a search to user's history."""
    users = load_users()
    email = email.lower().strip()
    if email not in users:
        return
    search["timestamp"] = datetime.now().strftime("%d %b %Y, %I:%M %p")
    users[email]["searches"].append(search)
    # Keep last 20 searches only
    users[email]["searches"] = users[email]["searches"][-20:]
    save_users(users)

def save_chat_history(email: str, session_key: str, messages: list):
    """Save chat history for a specific search session."""
    users = load_users()
    email = email.lower().strip()
    if email not in users:
        return
    if "chat_history" not in users[email]:
        users[email]["chat_history"] = {}
    users[email]["chat_history"][session_key] = messages[-20:]  # keep last 20
    save_users(users)

def get_user_data(email: str) -> dict:
    users = load_users()
    return users.get(email.lower().strip(), {})

def get_search_history(email: str) -> list:
    user = get_user_data(email)
    return user.get("searches", [])

def get_chat_history(email: str, session_key: str) -> list:
    user = get_user_data(email)
    return user.get("chat_history", {}).get(session_key, [])
