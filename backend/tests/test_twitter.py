import pytest
from backend.services.twitter_service import TwitterService


@pytest.fixture
def twitter():
    service = TwitterService()
    service.stub_mode = True
    return service


@pytest.mark.asyncio
async def test_post_tweet_stub(twitter):
    tweet_id = await twitter.post_tweet("Hello world!")
    assert tweet_id.startswith("stub_")


@pytest.mark.asyncio
async def test_post_thread_stub(twitter):
    tweets = ["1/ First tweet", "2/ Second tweet", "3/ Third tweet"]
    ids = await twitter.post_thread(tweets)
    assert len(ids) == 3
    assert all(id.startswith("stub_") for id in ids)


@pytest.mark.asyncio
async def test_get_tweet_metrics_stub(twitter):
    metrics = await twitter.get_tweet_metrics("stub_123")
    assert "impressions" in metrics
    assert "likes" in metrics
    assert "reposts" in metrics
    assert "comments" in metrics
    assert metrics["impressions"] > 0
