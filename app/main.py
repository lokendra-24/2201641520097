from __future__ import annotations
import re, secrets, string
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from app.core.config import get_settings
from app.models.schemas import CreateShortURLReq, CreateShortURLRes, StatsRes, ClickInfo
from app.services.logger import Log
from app.storage.memory import DB, make_record, iso, expired

app = FastAPI(title="URL Shortener (Backend Test)")

BASE62 = string.ascii_lowercase + string.ascii_uppercase + string.digits
CODE_RE = re.compile(r"^[A-Za-z0-9_-]{3,24}$")

def gen_code(n: int = 6) -> str:
    return "".join(secrets.choice(BASE62) for _ in range(n))

def unique_code() -> str:
    code = gen_code()
    while code in DB:
        code = gen_code()
    return code

def my_origin(request: Request) -> str:
    s = get_settings()
    # scheme/host/port used in return link
    host = request.headers.get("host", f"{s.APP_HOST}:{s.APP_PORT}")
    scheme = request.url.scheme or "http"
    return f"{scheme}://{host}"

@app.post("/shorturls", response_model=CreateShortURLRes, status_code=201)
async def create_short_url(req: CreateShortURLReq, request: Request):
    # shortcode rule: alphanumeric/underscore/dash, 3..24
    code = req.shortcode.strip() if req.shortcode else unique_code()
    if not CODE_RE.fullmatch(code):
        Log("backend", "warn", "route", f"invalid shortcode attempted: {code}")
        raise HTTPException(status_code=400, detail="invalid shortcode format")

    if code in DB:  # collision if custom provided
        Log("backend", "warn", "route", f"shortcode collision: {code}")
        raise HTTPException(status_code=409, detail="shortcode already exists")

    DB[code] = make_record(str(req.url), req.validity or 30)
    Log("backend", "info", "service", f"created short url code={code}")

    short_link = f"{my_origin(request)}/{code}"
    return CreateShortURLRes(shortLink=short_link, expiry=iso(DB[code]["expiry"]))

@app.get("/shorturls/{code}", response_model=StatsRes)
async def get_stats(code: str):
    if code not in DB:
        Log("backend", "warn", "route", f"stats for missing code={code}")
        raise HTTPException(status_code=404, detail="shortcode not found")

    rec = DB[code]
    return StatsRes(
        totalClicks=len(rec["clicks"]),
        originalURL=rec["url"],
        createdAt=iso(rec["createdAt"]),
        expiry=iso(rec["expiry"]),
        clicks=[ClickInfo(**c) for c in rec["clicks"]],
    )

# redirection must come after /shorturls routes
@app.get("/{code}")
async def redirect(code: str, request: Request):
    if code not in DB:
        Log("backend", "warn", "route", f"redirect missing code={code}")
        raise HTTPException(status_code=404, detail="shortcode not found")

    rec = DB[code]
    if expired(rec):
        Log("backend", "info", "route", f"expired link used code={code}")
        raise HTTPException(status_code=410, detail="short link expired")

    # record click
    click = {
        "timestamp": iso(rec["createdAt"].__class__.now(rec["createdAt"].tzinfo)),
        "referrer": request.headers.get("referer"),
        "userAgent": request.headers.get("user-agent"),
        "ip": request.client.host if request.client else None,
    }
    rec["clicks"].append(click)
    Log("backend", "info", "service", f"click code={code}")

    return RedirectResponse(url=rec["url"], status_code=307)
