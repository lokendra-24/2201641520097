from __future__ import annotations
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse, JSONResponse
from pydantic import BaseModel, Field
from datetime import datetime
from pathlib import Path
import sys

# --- Make Logging Middleware importable (path to "Logging Middleware") ---
ROOT_DIR = Path(__file__).resolve().parents[1]      # ...\2201641520097
LOGGER_DIR = ROOT_DIR / "Logging Middleware"
sys.path.append(str(LOGGER_DIR))

from pylogger import init_logger, log  # type: ignore

from . import db
from .utils import is_valid_url, generate_shortcode

app = FastAPI(title="URL Shortener (Backend Test Submission)")

# Initialize DB on startup
@app.on_event("startup")
def on_startup():
    db.init_db()
    # Initialize logger from env (.env will be loaded by pylogger via python-dotenv)
    # If envs are set, this will configure the logger; otherwise it will raise on first use.
    try:
        init_logger()  # uses env: LOGGER_BASE_URL, LOGGER_ACCESS_TOKEN
        log(stack="backend", level="info", package="service", message="service_startup")
    except Exception as e:
        # Do not crash service if logger not configured; continue.
        print("Logger init issue:", e)

@app.get("/health")
def health():
    log(stack="backend", level="info", package="route", message="health_check")
    return {"status": "ok", "time": datetime.utcnow().isoformat()}

class CreateShortURLBody(BaseModel):
    url: str = Field(..., description="Original URL to shorten")
    validity: int | None = Field(default=None, description="Validity in minutes (default 30)")
    shortcode: str | None = Field(default=None, description="Custom code (must be unique)")

@app.post("/shorturls")
def create_short_url(body: CreateShortURLBody):
    # Log request start
    log(stack="backend", level="info", package="controller", message="create_shorturl_request")

    # Validate URL
    if not is_valid_url(body.url):
        log(stack="backend", level="warn", package="controller", message="invalid_url")
        raise HTTPException(status_code=400, detail="Invalid URL. Must start with http:// or https://")

    validity = body.validity if body.validity and body.validity > 0 else 30
    code = (body.shortcode or generate_shortcode()).strip()

    # Ensure uniqueness
    existing = db.find_url(code)
    if existing:
        log(stack="backend", level="warn", package="db", message="duplicate_shortcode_attempt")
        raise HTTPException(status_code=409, detail="Shortcode already exists. Choose another or omit to auto-generate.")

    # Create
    created_at, expires_at = db.create_short_url(original_url=body.url, code=code, validity_minutes=validity)
    log(stack="backend", level="info", package="service", message=f"shorturl_created:{code}")

    short_link = f"/{code}"  # relative; you can prefix with base domain when deploying
    return {"shortLink": short_link, "code": code, "created_at": created_at, "expires_at": expires_at}

@app.get("/shorturls/{code}")
def get_stats(code: str):
    row = db.find_url(code)
    if not row:
        log(stack="backend", level="warn", package="db", message=f"stats_not_found:{code}")
        raise HTTPException(status_code=404, detail="Shortcode not found")

    # Check expiry
    expires_at = datetime.fromisoformat(row["expires_at"])
    if datetime.utcnow() > expires_at:
        log(stack="backend", level="warn", package="service", message=f"stats_expired:{code}")
        raise HTTPException(status_code=410, detail="Link expired")

    stats = db.get_stats(code)
    log(stack="backend", level="info", package="service", message=f"stats_retrieved:{code}")
    return stats

@app.get("/{code}")
def redirect(code: str, request: Request):
    row = db.find_url(code)
    if not row:
        log(stack="backend", level="warn", package="route", message=f"redirect_not_found:{code}")
        raise HTTPException(status_code=404, detail="Shortcode not found")

    # Expiry check
    expires_at = datetime.fromisoformat(row["expires_at"])
    if datetime.utcnow() > expires_at:
        log(stack="backend", level="warn", package="service", message=f"redirect_expired:{code}")
        raise HTTPException(status_code=410, detail="Link expired")

    # Record click
    referrer = request.headers.get("referer")
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    db.add_click(code, referrer, ip, ua)
    log(stack="backend", level="info", package="handler", message=f"redirect_click:{code}")

    return RedirectResponse(url=row["original_url"])
