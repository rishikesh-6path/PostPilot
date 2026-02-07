from datetime import datetime
from pydantic import BaseModel


class PostResponse(BaseModel):
    id: int
    platform: str
    content: str
    linkedin_content: str | None = None
    status: str
    scheduled_at: datetime | None = None
    published_at: datetime | None = None
    topic: str | None = None
    hashtags: list[str] | None = None
    platform_post_id: str | None = None
    error_message: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class GenerateResponse(BaseModel):
    platform: str
    content: str
    linkedin_content: str | None = None
    hashtags: list[str] = []
    topic: str


class ThreadResponse(BaseModel):
    topic: str
    tweets: list[str]
    num_tweets: int


class CalendarDay(BaseModel):
    date: str
    topic: str
    platform: str
    content_idea: str | None = None


class CalendarResponse(BaseModel):
    niche: str
    days: list[CalendarDay]


class AnalyticsSummary(BaseModel):
    total_posts: int = 0
    total_impressions: int = 0
    total_likes: int = 0
    total_reposts: int = 0
    total_comments: int = 0
    total_clicks: int = 0
    platform_breakdown: dict = {}


class HealthResponse(BaseModel):
    status: str
    service: str
