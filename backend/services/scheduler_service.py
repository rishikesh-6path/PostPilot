import logging
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger

from backend.database.db import AsyncSessionLocal
from backend.models.database import Post
from backend.services.twitter_service import twitter_service
from backend.services.linkedin_service import linkedin_service

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


def start_scheduler():
    if not scheduler.running:
        scheduler.start()
        logger.info("Scheduler started")


def shutdown_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler shut down")


def schedule_post(post_id: int, scheduled_at: datetime):
    job_id = f"publish_post_{post_id}"
    scheduler.add_job(
        publish_scheduled_post,
        trigger=DateTrigger(run_date=scheduled_at),
        id=job_id,
        replace_existing=True,
        args=[post_id],
    )
    logger.info("Scheduled post %d for %s (job: %s)", post_id, scheduled_at, job_id)


def cancel_scheduled_post(post_id: int):
    job_id = f"publish_post_{post_id}"
    try:
        scheduler.remove_job(job_id)
        logger.info("Cancelled scheduled post %d", post_id)
    except Exception:
        logger.warning("No scheduled job found for post %d", post_id)


async def publish_scheduled_post(post_id: int):
    async with AsyncSessionLocal() as db:
        post = await db.get(Post, post_id)
        if not post:
            logger.error("Post %d not found for scheduled publish", post_id)
            return

        post.status = "publishing"
        await db.commit()

        try:
            if post.platform in ("twitter", "both"):
                content = post.content
                # Detect thread (JSON array)
                import json
                try:
                    tweets = json.loads(content)
                    if isinstance(tweets, list):
                        ids = await twitter_service.post_thread(tweets)
                        post.platform_post_id = ",".join(ids)
                    else:
                        raise ValueError("not a list")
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
            logger.info("Published post %d", post_id)

        except Exception as e:
            post.status = "failed"
            post.error_message = str(e)
            logger.error("Failed to publish post %d: %s", post_id, e)

        await db.commit()
