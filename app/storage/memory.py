from __future__ import annotations
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any

# { code: {url, createdAt, expiry, clicks:[{ts, referrer, ua, ip}] } }
DB: Dict[str, Dict[str, Any]] = {}

def now_utc() -> datetime:
    return datetime.now(timezone.utc)

def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00","Z")

def make_record(url: str, minutes: int) -> Dict[str, Any]:
    created = now_utc()
    return {"url": url, "createdAt": created, "expiry": created + timedelta(minutes=minutes), "clicks": []}

def expired(rec: Dict[str, Any]) -> bool:
    return now_utc() >= rec["expiry"]
