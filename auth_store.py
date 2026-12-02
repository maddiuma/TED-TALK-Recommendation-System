"""Local account and per-user preference storage for the TED Talks app.

Passwords are PBKDF2-HMAC-SHA256 hashes; plaintext passwords are never stored.
SQLite is suitable for local/demo use. For multi-instance production hosting,
replace this with a managed database and persistent secrets/storage.
"""
from __future__ import annotations
import hashlib, hmac, os, re, sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data" / "user_accounts.sqlite3"
ITERATIONS = 310_000


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_db():
    with _connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        # Link optional research-dataset identities to private login accounts.
        conn.execute("""CREATE TABLE IF NOT EXISTS preferences (
            username TEXT NOT NULL COLLATE NOCASE,
            talk_id TEXT NOT NULL,
            rating INTEGER,
            saved INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (username, talk_id),
            FOREIGN KEY(username) REFERENCES users(username) ON DELETE CASCADE
        )""")
        columns = {row[1] for row in conn.execute("PRAGMA table_info(users)").fetchall()}
        if "dataset_user_id" not in columns:
            conn.execute("ALTER TABLE users ADD COLUMN dataset_user_id TEXT")
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_dataset_user_id ON users(dataset_user_id)")
        conn.execute("""CREATE TABLE IF NOT EXISTS user_interests (
            username TEXT NOT NULL COLLATE NOCASE,
            interest TEXT NOT NULL,
            PRIMARY KEY(username, interest),
            FOREIGN KEY(username) REFERENCES users(username) ON DELETE CASCADE
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS watch_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL COLLATE NOCASE,
            talk_id TEXT NOT NULL,
            title TEXT NOT NULL,
            speaker TEXT NOT NULL,
            url TEXT NOT NULL,
            watched_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(username) REFERENCES users(username) ON DELETE CASCADE
        )""")


def validate_username(username: str) -> str:
    username = username.strip()
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", username):
        raise ValueError("Username must be 3–30 characters and use letters, numbers, dots, underscores or hyphens.")
    return username


def register(username: str, password: str, dataset_user_id: str | None = None):
    username = validate_username(username)
    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    try:
        with _connect() as conn:
            conn.execute("INSERT INTO users(username,password_hash,salt,dataset_user_id) VALUES(?,?,?,?)",
                         (username, digest.hex(), salt.hex(), dataset_user_id))
    except sqlite3.IntegrityError as exc:
        if dataset_user_id:
            raise ValueError("That research profile is already linked to another account.") from exc
        raise ValueError("That username is already registered. Please log in instead.") from exc


def authenticate(username: str, password: str) -> bool:
    with _connect() as conn:
        row = conn.execute("SELECT password_hash,salt FROM users WHERE username=?", (username.strip(),)).fetchone()
    if not row:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(row[1]), ITERATIONS)
    return hmac.compare_digest(digest.hex(), row[0])


def load_user_data(username: str):
    with _connect() as conn:
        rows = conn.execute("SELECT talk_id,rating,saved FROM preferences WHERE username=?", (username,)).fetchall()
        interests = conn.execute("SELECT interest FROM user_interests WHERE username=? ORDER BY interest", (username,)).fetchall()
    ratings = {str(t): int(r) for t, r, _ in rows if r is not None}
    saved = [str(t) for t, _, s in rows if s]
    return ratings, saved, [x[0] for x in interests]


def save_rating(username: str, talk_id: str, rating: int):
    with _connect() as conn:
        conn.execute("""INSERT INTO preferences(username,talk_id,rating,saved) VALUES(?,?,?,0)
            ON CONFLICT(username,talk_id) DO UPDATE SET rating=excluded.rating""", (username, str(talk_id), int(rating)))


def set_saved(username: str, talk_id: str, saved: bool):
    with _connect() as conn:
        if saved:
            conn.execute("""INSERT INTO preferences(username,talk_id,saved) VALUES(?,?,1)
                ON CONFLICT(username,talk_id) DO UPDATE SET saved=1""", (username, str(talk_id)))
        else:
            conn.execute("UPDATE preferences SET saved=0 WHERE username=? AND talk_id=?", (username, str(talk_id)))


def save_interests(username: str, interests: list[str]):
    with _connect() as conn:
        conn.execute("DELETE FROM user_interests WHERE username=?", (username,))
        conn.executemany("INSERT OR IGNORE INTO user_interests(username,interest) VALUES(?,?)",
                         [(username, str(x)) for x in interests])


def dataset_user_for_account(username: str) -> str | None:
    with _connect() as conn:
        row = conn.execute("SELECT dataset_user_id FROM users WHERE username=?", (username.strip(),)).fetchone()
    return row[0] if row else None


def available_dataset_users(interaction_csv: str | Path) -> list[str]:
    import pandas as pd
    path = Path(interaction_csv)
    if not path.exists():
        return []
    frame = pd.read_csv(path, usecols=["user_id"])
    ids = sorted(frame["user_id"].dropna().astype(str).unique().tolist())
    with _connect() as conn:
        claimed = {row[0] for row in conn.execute("SELECT dataset_user_id FROM users WHERE dataset_user_id IS NOT NULL").fetchall()}
    return [item for item in ids if item not in claimed]


def record_watch_click(username: str, talk_id: str, title: str, speaker: str, url: str):
    """Record that this account clicked to open a talk on TED (not verified playback)."""
    with _connect() as conn:
        conn.execute(
            "INSERT INTO watch_history(username,talk_id,title,speaker,url) VALUES(?,?,?,?,?)",
            (username, str(talk_id), str(title), str(speaker), str(url)),
        )


def load_watch_history(username: str, limit: int = 100):
    with _connect() as conn:
        return conn.execute(
            "SELECT talk_id,title,speaker,url,watched_at FROM watch_history "
            "WHERE username=? ORDER BY id DESC LIMIT ?",
            (username, int(limit)),
        ).fetchall()


def clear_watch_history(username: str):
    with _connect() as conn:
        conn.execute("DELETE FROM watch_history WHERE username=?", (username,))
