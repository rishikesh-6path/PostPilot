import os
import logging
import uuid

logger = logging.getLogger(__name__)

TWITTER_API_KEY = os.getenv("TWITTER_API_KEY", "")
TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET", "")
TWITTER_ACCESS_TOKEN = os.getenv("TWITTER_ACCESS_TOKEN", "")
TWITTER_ACCESS_SECRET = os.getenv("TWITTER_ACCESS_SECRET", "")
TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "")


class TwitterService:
    def __init__(self):
        self.stub_mode = not all([
            TWITTER_API_KEY, TWITTER_API_SECRET,
            TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET,
        ])
        self._client = None
        self._api = None

        if self.stub_mode:
            logger.warning("Twitter API keys not configured — running in stub mode")
        else:
            self._init_client()

    def _init_client(self):
        import tweepy
        self._client = tweepy.Client(
            consumer_key=TWITTER_API_KEY,
            consumer_secret=TWITTER_API_SECRET,
            access_token=TWITTER_ACCESS_TOKEN,
            access_token_secret=TWITTER_ACCESS_SECRET,
            bearer_token=TWITTER_BEARER_TOKEN,
        )

    async def post_tweet(self, content: str) -> str:
        if self.stub_mode:
            fake_id = f"stub_{uuid.uuid4().hex[:12]}"
            logger.info("STUB: Would post tweet, returning fake ID: %s", fake_id)
            return fake_id

        response = self._client.create_tweet(text=content)
        tweet_id = str(response.data["id"])
        logger.info("Posted tweet: %s", tweet_id)
        return tweet_id

    async def post_thread(self, tweets: list[str]) -> list[str]:
        if self.stub_mode:
            fake_ids = [f"stub_{uuid.uuid4().hex[:12]}" for _ in tweets]
            logger.info("STUB: Would post thread of %d tweets", len(tweets))
            return fake_ids

        tweet_ids = []
        reply_to = None
        for tweet_text in tweets:
            if reply_to:
                response = self._client.create_tweet(
                    text=tweet_text, in_reply_to_tweet_id=reply_to
                )
            else:
                response = self._client.create_tweet(text=tweet_text)
            tweet_id = str(response.data["id"])
            tweet_ids.append(tweet_id)
            reply_to = tweet_id
        logger.info("Posted thread of %d tweets", len(tweet_ids))
        return tweet_ids

    async def get_tweet_metrics(self, tweet_id: str) -> dict:
        if self.stub_mode:
            logger.info("STUB: Returning mock metrics for tweet %s", tweet_id)
            return {
                "impressions": 150,
                "likes": 12,
                "reposts": 3,
                "comments": 2,
                "clicks": 8,
            }

        response = self._client.get_tweet(
            tweet_id,
            tweet_fields=["public_metrics"],
        )
        metrics = response.data.get("public_metrics", {})
        return {
            "impressions": metrics.get("impression_count", 0),
            "likes": metrics.get("like_count", 0),
            "reposts": metrics.get("retweet_count", 0),
            "comments": metrics.get("reply_count", 0),
            "clicks": 0,
        }


twitter_service = TwitterService()
