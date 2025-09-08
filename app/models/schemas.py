from pydantic import BaseModel, AnyUrl, Field
from typing import Optional, List, Dict

class CreateShortURLReq(BaseModel):
    url: AnyUrl
    validity: Optional[int] = Field(default=30, ge=1)  # minutes
    shortcode: Optional[str] = None                   # optional custom

class CreateShortURLRes(BaseModel):
    shortLink: str
    expiry: str

class ClickInfo(BaseModel):
    timestamp: str
    referrer: str | None = None
    userAgent: str | None = None
    ip: str | None = None

class StatsRes(BaseModel):
    totalClicks: int
    originalURL: str
    createdAt: str
    expiry: str
    clicks: List[ClickInfo]
