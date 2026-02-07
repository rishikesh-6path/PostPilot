import os
import logging
from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
import json
from datetime import datetime
from sqlalchemy import select, func as sql_func
from dotenv import load_dotenv

load_dotenv()

# ─── Logging ─────────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("postpilot")

# ─── Env Validation ─────────────────────────────────────────────────────────

def _validate_env():
    if not os.getenv("GROK_API_KEY"):
        logger.warning("GROK_API_KEY not set — content generation will fail")
    if not os.getenv("TWITTER_API_KEY"):
        logger.warning("TWITTER_API_KEY not set — Twitter service in stub mode")
    if not os.getenv("LINKEDIN_ACCESS_TOKEN"):
        logger.warning("LINKEDIN_ACCESS_TOKEN not set — LinkedIn service in stub mode")

_validate_env()

from backend.database.db import init_db, get_db  # noqa: E402
from backend.models.database import Post  # noqa: E402
from backend.models.requests import (  # noqa: E402
    GenerateRequest,
    ThreadRequest,
    RepurposeRequest,
    CalendarRequest,
    SavePostRequest,
    SchedulePostRequest,
    PublishPostRequest,
)
from backend.models.responses import (  # noqa: E402
    PostResponse,
    GenerateResponse,
    ThreadResponse,
    CalendarDay,
    CalendarResponse,
    AnalyticsSummary,
)
from backend.models.database import Analytics  # noqa: E402
from backend.services.grok_service import grok_service  # noqa: E402
from backend.services.scheduler_service import (  # noqa: E402
    start_scheduler, shutdown_scheduler, schedule_post, publish_scheduled_post,
)
from backend.services.twitter_service import twitter_service  # noqa: E402
from backend.services.linkedin_service import linkedin_service  # noqa: E402


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    start_scheduler()
    yield
    shutdown_scheduler()


app = FastAPI(
    title="PostPilot",
    description="Social Media Manager Automation System",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Global Exception Handler ───────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled error on %s %s: %s", request.method, request.url.path, exc, exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


# ─── Health ──────────────────────────────────────────────────────────────────

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "PostPilot"}


# ─── Content Generation (PP-05) ─────────────────────────────────────────────

@app.post("/api/generate", response_model=GenerateResponse)
async def generate_content(req: GenerateRequest):
    if req.platform == "twitter":
        result = await grok_service.generate_twitter_post(req.topic, req.tone)
        return GenerateResponse(
            platform="twitter",
            content=result["content"],
            hashtags=result.get("hashtags", []),
            topic=req.topic,
        )
    elif req.platform == "linkedin":
        result = await grok_service.generate_linkedin_post(req.topic, req.tone)
        return GenerateResponse(
            platform="linkedin",
            content=result["content"],
            hashtags=result.get("hashtags", []),
            topic=req.topic,
        )
    else:  # both
        result = await grok_service.generate_cross_platform(req.topic, req.tone)
        return GenerateResponse(
            platform="both",
            content=result["twitter"]["content"],
            linkedin_content=result["linkedin"]["content"],
            hashtags=result["twitter"].get("hashtags", [])
            + result["linkedin"].get("hashtags", []),
            topic=req.topic,
        )


@app.post("/api/generate/thread", response_model=ThreadResponse)
async def generate_thread(req: ThreadRequest):
    result = await grok_service.generate_thread(req.topic, req.num_tweets, req.tone)
    tweets = result.get("tweets", [])
    return ThreadResponse(
        topic=req.topic,
        tweets=tweets,
        num_tweets=len(tweets),
    )


@app.post("/api/repurpose", response_model=GenerateResponse)
async def repurpose_content(req: RepurposeRequest):
    result = await grok_service.repurpose_content(
        req.content, req.source_platform, req.target_platform
    )
    return GenerateResponse(
        platform=req.target_platform,
        content=result["content"],
        hashtags=result.get("hashtags", []),
        topic="repurposed",
    )


@app.post("/api/calendar/suggest", response_model=CalendarResponse)
async def suggest_calendar(req: CalendarRequest):
    result = await grok_service.suggest_content_calendar(req.niche, req.days)
    days = [
        CalendarDay(
            date=d.get("date", ""),
            topic=d.get("topic", ""),
            platform=d.get("platform", "twitter"),
            content_idea=d.get("content_idea"),
        )
        for d in result.get("days", [])
    ]
    return CalendarResponse(niche=req.niche, days=days)


# ─── Post CRUD (PP-06) ──────────────────────────────────────────────────────

@app.post("/api/posts/save", response_model=PostResponse)
async def save_post(req: SavePostRequest, db: AsyncSession = Depends(get_db)):
    post = Post(
        platform=req.platform,
        content=req.content,
        linkedin_content=req.linkedin_content,
        topic=req.topic,
        hashtags=req.hashtags,
        status="draft",
    )
    db.add(post)
    await db.commit()
    await db.refresh(post)
    return PostResponse.model_validate(post)


@app.get("/api/posts", response_model=list[PostResponse])
async def list_posts(
    platform: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    query = select(Post).order_by(Post.created_at.desc())
    if platform:
        query = query.where(Post.platform == platform)
    if status:
        query = query.where(Post.status == status)
    result = await db.execute(query)
    posts = result.scalars().all()
    return [PostResponse.model_validate(p) for p in posts]


@app.get("/api/posts/{post_id}", response_model=PostResponse)
async def get_post(post_id: int, db: AsyncSession = Depends(get_db)):
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return PostResponse.model_validate(post)


@app.delete("/api/posts/{post_id}")
async def delete_post(post_id: int, db: AsyncSession = Depends(get_db)):
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    await db.delete(post)
    await db.commit()
    return {"message": "Post deleted", "id": post_id}


# ─── Publishing & Scheduling (PP-10) ────────────────────────────────────────

@app.post("/api/posts/schedule", response_model=PostResponse)
async def schedule_post_endpoint(req: SchedulePostRequest, db: AsyncSession = Depends(get_db)):
    post = await db.get(Post, req.post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    if post.status not in ("draft", "scheduled"):
        raise HTTPException(status_code=400, detail=f"Cannot schedule a post with status '{post.status}'")

    scheduled_dt = datetime.fromisoformat(req.scheduled_at)
    post.scheduled_at = scheduled_dt
    post.status = "scheduled"
    await db.commit()
    await db.refresh(post)

    schedule_post(post.id, scheduled_dt)
    return PostResponse.model_validate(post)


@app.post("/api/posts/publish", response_model=PostResponse)
async def publish_post_endpoint(req: PublishPostRequest, db: AsyncSession = Depends(get_db)):
    post = await db.get(Post, req.post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    if post.status not in ("draft", "scheduled"):
        raise HTTPException(status_code=400, detail=f"Cannot publish a post with status '{post.status}'")

    post.status = "publishing"
    await db.commit()

    try:
        if post.platform in ("twitter", "both"):
            content = post.content
            try:
                tweets = json.loads(content)
                if isinstance(tweets, list):
                    ids = await twitter_service.post_thread(tweets)
                    post.platform_post_id = ",".join(ids)
                else:
                    raise ValueError()
            except (json.JSONDecodeError, ValueError):
                tweet_id = await twitter_service.post_tweet(content)
                post.platform_post_id = tweet_id

        if post.platform in ("linkedin", "both"):
            li_content = post.linkedin_content or post.content
            urn = await linkedin_service.create_post(li_content)
            if post.platform_post_id:
                post.platform_post_id += f",{urn}"
            else:
                post.platform_post_id = urn

        post.status = "published"
        post.published_at = datetime.now(tz=None)

    except Exception as e:
        post.status = "failed"
        post.error_message = str(e)

    await db.commit()
    await db.refresh(post)
    return PostResponse.model_validate(post)


# ─── Analytics (PP-11) ──────────────────────────────────────────────────────

async def refresh_analytics(post_id: int, db: AsyncSession):
    post = await db.get(Post, post_id)
    if not post or not post.platform_post_id:
        return

    platform_ids = post.platform_post_id.split(",")
    metrics = {"impressions": 0, "likes": 0, "reposts": 0, "comments": 0, "clicks": 0}

    for pid in platform_ids:
        if pid.startswith("urn:li:"):
            m = await linkedin_service.get_post_metrics(pid)
        else:
            m = await twitter_service.get_tweet_metrics(pid)
        for k in metrics:
            metrics[k] += m.get(k, 0)

    # Upsert analytics record
    result = await db.execute(select(Analytics).where(Analytics.post_id == post_id))
    existing = result.scalar_one_or_none()
    if existing:
        for k, v in metrics.items():
            setattr(existing, k, v)
        existing.fetched_at = datetime.now(tz=None)
    else:
        analytics = Analytics(post_id=post_id, **metrics)
        db.add(analytics)
    await db.commit()


@app.get("/api/analytics/summary", response_model=AnalyticsSummary)
async def analytics_summary(
    platform: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    query = select(
        sql_func.count(Analytics.id).label("total_posts"),
        sql_func.coalesce(sql_func.sum(Analytics.impressions), 0).label("total_impressions"),
        sql_func.coalesce(sql_func.sum(Analytics.likes), 0).label("total_likes"),
        sql_func.coalesce(sql_func.sum(Analytics.reposts), 0).label("total_reposts"),
        sql_func.coalesce(sql_func.sum(Analytics.comments), 0).label("total_comments"),
        sql_func.coalesce(sql_func.sum(Analytics.clicks), 0).label("total_clicks"),
    )
    if platform:
        query = query.join(Post, Analytics.post_id == Post.id).where(Post.platform == platform)

    result = await db.execute(query)
    row = result.one()

    # Platform breakdown
    breakdown_query = (
        select(
            Post.platform,
            sql_func.count(Analytics.id).label("count"),
            sql_func.coalesce(sql_func.sum(Analytics.impressions), 0).label("impressions"),
            sql_func.coalesce(sql_func.sum(Analytics.likes), 0).label("likes"),
        )
        .join(Post, Analytics.post_id == Post.id)
        .group_by(Post.platform)
    )
    breakdown_result = await db.execute(breakdown_query)
    platform_breakdown = {
        r.platform: {"count": r.count, "impressions": r.impressions, "likes": r.likes}
        for r in breakdown_result.all()
    }

    return AnalyticsSummary(
        total_posts=row.total_posts,
        total_impressions=row.total_impressions,
        total_likes=row.total_likes,
        total_reposts=row.total_reposts,
        total_comments=row.total_comments,
        total_clicks=row.total_clicks,
        platform_breakdown=platform_breakdown,
    )
