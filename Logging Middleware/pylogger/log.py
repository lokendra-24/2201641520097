from __future__ import annotations
import os
import time
import threading
from typing import Literal, Optional, Dict, Any
import requests
from dotenv import load_dotenv

from .exceptions import LoggerNotInitialized, InvalidLogValue

# Load envs if present
load_dotenv()

# Allowed values as per assignment (all lowercase)
STACK_ALLOWED = {"backend", "frontend"}
LEVEL_ALLOWED = {"debug", "info", "warn", "error", "fatal"}
PACKAGE_BACKEND = {"cache", "controller", "cron_job", "db", "domain", "handler", "repository", "route", "service"}
PACKAGE_FRONTEND = {"component", "hook", "page", "state", "style"}
PACKAGE_COMMON = {"auth", "config", "middleware", "utils"}

_STATE_LOCK = threading.Lock()
_STATE: Dict[str, Any] = {
    "base_url": None,     # e.g., http://20.244.56.144/evaluation-service
    "access_token": None, # Bearer token string
    "timeout": 5,         # seconds
}

def init_logger(
    base_url: Optional[str] = None,
    access_token: Optional[str] = None,
    timeout: int = 5,
) -> None:
    """
    Initialize logger configuration.

    Env fallbacks:
      LOGGER_BASE_URL -> e.g. http://20.244.56.144/evaluation-service
      LOGGER_ACCESS_TOKEN -> Bearer token from /auth
      LOGGER_TIMEOUT -> request timeout seconds
    """
    base_url = base_url or os.getenv("LOGGER_BASE_URL")
    access_token = access_token or os.getenv("LOGGER_ACCESS_TOKEN")
    timeout = int(os.getenv("LOGGER_TIMEOUT", timeout))

    if not base_url:
        raise ValueError("LOGGER_BASE_URL not set. Call init_logger(base_url=...) or set env.")
    if not access_token:
        raise ValueError("LOGGER_ACCESS_TOKEN not set. Call init_logger(access_token=...) or set env.")

    base_url = base_url.rstrip("/")

    with _STATE_LOCK:
        _STATE["base_url"] = base_url
        _STATE["access_token"] = access_token
        _STATE["timeout"] = timeout

def _ensure_inited() -> None:
    if not _STATE["base_url"] or not _STATE["access_token"]:
        raise LoggerNotInitialized("Logger not initialized. Call init_logger() first.")

def _validate(stack: str, level: str, package: str) -> None:
    if stack not in STACK_ALLOWED:
        raise InvalidLogValue(f"stack must be one of {sorted(STACK_ALLOWED)}, got '{stack}'")
    if level not in LEVEL_ALLOWED:
        raise InvalidLogValue(f"level must be one of {sorted(LEVEL_ALLOWED)}, got '{level}'")
    if package in PACKAGE_COMMON:
        return
    if stack == "backend" and package not in PACKAGE_BACKEND:
        raise InvalidLogValue(f"package must be backend allowed or common; got '{package}'")
    if stack == "frontend" and package not in PACKAGE_FRONTEND:
        raise InvalidLogValue(f"package must be frontend allowed or common; got '{package}'")

def log(
    *,
    stack: Literal["backend", "frontend"],
    level: Literal["debug", "info", "warn", "error", "fatal"],
    package: str,
    message: str,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Send a log entry to Test Server.

    Body (as per assignment):
      {
        "stack": "backend|frontend",
        "level": "debug|info|warn|error|fatal",
        "package": "<allowed>",
        "message": "string"
      }
    """
    _ensure_inited()

    stack = stack.strip().lower()
    level = level.strip().lower()
    package = package.strip().lower()

    _validate(stack, level, package)

    payload = {
        "stack": stack,
        "level": level,
        "package": package,
        "message": message,
    }

    url = f"{_STATE['base_url']}/logs"
    headers = {
        "Authorization": f"Bearer {_STATE['access_token']}",
        "Content-Type": "application/json",
    }

    started = time.perf_counter()
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=_STATE["timeout"])
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, dict):
            data["_client_duration_ms"] = duration_ms
            if extra:
                data["_extra"] = extra
        return data
    except requests.RequestException as e:
        return {"error": "log_failed", "detail": str(e)}
