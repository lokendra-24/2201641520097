import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Tuple, List, Dict, Any

DB_PATH = Path(__file__).with_name("data.sqlite3")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS urls (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        original_url TEXT NOT NULL,
        created_at TEXT NOT NULL,
        expires_at TEXT NOT NULL
    );
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS clicks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT NOT NULL,
        clicked_at TEXT NOT NULL,
        referrer TEXT,
        ip TEXT,
        user_agent TEXT
    );
    """)
    conn.commit()
    conn.close()

def create_short_url(original_url: str, code: str, validity_minutes: int = 30) -> Tuple[str, str]:
    now = datetime.utcnow()
    expires = now + timedelta(minutes=validity_minutes)
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO urls(code, original_url, created_at, expires_at) VALUES (?, ?, ?, ?)",
        (code, original_url, now.isoformat(), expires.isoformat())
    )
    conn.commit()
    conn.close()
    return (now.isoformat(), expires.isoformat())

def find_url(code: str) -> Optional[sqlite3.Row]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM urls WHERE code = ?", (code,))
    row = cur.fetchone()
    conn.close()
    return row

def add_click(code: str, referrer: Optional[str], ip: Optional[str], user_agent: Optional[str]) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO clicks(code, clicked_at, referrer, ip, user_agent) VALUES (?, ?, ?, ?, ?)",
        (code, datetime.utcnow().isoformat(), referrer, ip, user_agent)
    )
    conn.commit()
    conn.close()

def get_stats(code: str) -> Dict[str, Any]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM urls WHERE code = ?", (code,))
    url_row = cur.fetchone()
    if not url_row:
        conn.close()
        return {}
    cur.execute("SELECT COUNT(*) as cnt FROM clicks WHERE code = ?", (code,))
    cnt = cur.fetchone()["cnt"]
    cur.execute(
        "SELECT clicked_at, referrer, ip, user_agent FROM clicks WHERE code = ? ORDER BY id DESC",
        (code,)
    )
    clicks = [dict(r) for r in cur.fetchall()]
    conn.close()
    return {
        "code": url_row["code"],
        "original_url": url_row["original_url"],
        "created_at": url_row["created_at"],
        "expires_at": url_row["expires_at"],
        "clicks_total": cnt,
        "clicks": clicks
    }
