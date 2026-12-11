"""
auth.py
A very simple login system for the class demo.

Users are stored in users.json as {username: hashed_password}.
We never store the real password, only its SHA-256 "fingerprint" (hash).
NOTE: this is a teaching demo, not production security
(a real app would add a random "salt" and use a slow hash like bcrypt).
"""

import hashlib
import json
from pathlib import Path

USERS_FILE = Path(__file__).parent / "users.json"
DEMO_USERNAME = "demo"
DEMO_PASSWORD = "dna123"


def hash_password(password):
    """Turn a password into a SHA-256 hash (a fixed-length string of hex characters)."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def save_users(users):
    """Write the users dictionary to users.json."""
    USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")


def load_users():
    """Read users.json. If it does not exist yet, create it with the demo account."""
    if not USERS_FILE.exists():
        save_users({DEMO_USERNAME: hash_password(DEMO_PASSWORD)})
    return json.loads(USERS_FILE.read_text(encoding="utf-8"))


def check_login(username, password):
    """Return True if the username exists and the password hash matches."""
    users = load_users()
    username = username.strip().lower()
    if username not in users:
        return False
    return users[username] == hash_password(password)


def register_user(username, password, confirm_password):
    """Create a new account. Returns (success, message)."""
    username = username.strip().lower()
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if password != confirm_password:
        return False, "The two passwords do not match."
    users = load_users()
    if username in users:
        return False, "That username is already taken."
    users[username] = hash_password(password)
    save_users(users)
    return True, "Account created. You can sign in now."
