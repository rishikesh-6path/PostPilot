from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    topic: str = Field(..., min_length=1, description="Topic for content generation")
    platform: str = Field(..., pattern="^(twitter|linkedin|both)$")
    tone: str = Field(default="professional", description="Tone: professional, casual, humorous, etc.")


class ThreadRequest(BaseModel):
    topic: str = Field(..., min_length=1)
    num_tweets: int = Field(default=5, ge=2, le=15)
    tone: str = Field(default="informative")


class RepurposeRequest(BaseModel):
    content: str = Field(..., min_length=1)
    source_platform: str = Field(..., pattern="^(twitter|linkedin)$")
    target_platform: str = Field(..., pattern="^(twitter|linkedin)$")


class CalendarRequest(BaseModel):
    niche: str = Field(..., min_length=1, description="Content niche or industry")
    days: int = Field(default=7, ge=1, le=30)


class SavePostRequest(BaseModel):
    platform: str = Field(..., pattern="^(twitter|linkedin|both)$")
    content: str = Field(..., min_length=1)
    linkedin_content: str | None = None
    topic: str | None = None
    hashtags: list[str] | None = None


class SchedulePostRequest(BaseModel):
    post_id: int
    scheduled_at: str = Field(..., description="ISO 8601 datetime string")


class PublishPostRequest(BaseModel):
    post_id: int
