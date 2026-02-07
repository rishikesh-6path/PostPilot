import json
import pytest
from unittest.mock import AsyncMock, patch

pytestmark = pytest.mark.asyncio


async def test_health(client):
    res = await client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"


async def test_save_post(client):
    res = await client.post("/api/posts/save", json={
        "platform": "twitter",
        "content": "Test tweet content",
        "topic": "testing",
        "hashtags": ["#test"],
    })
    assert res.status_code == 200
    data = res.json()
    assert data["platform"] == "twitter"
    assert data["status"] == "draft"
    assert data["content"] == "Test tweet content"


async def test_list_posts(client):
    # Save two posts
    await client.post("/api/posts/save", json={"platform": "twitter", "content": "Tweet 1"})
    await client.post("/api/posts/save", json={"platform": "linkedin", "content": "Post 1"})

    # List all
    res = await client.get("/api/posts")
    assert res.status_code == 200
    assert len(res.json()) == 2

    # Filter by platform
    res = await client.get("/api/posts?platform=twitter")
    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["platform"] == "twitter"


async def test_get_post(client):
    save_res = await client.post("/api/posts/save", json={"platform": "twitter", "content": "Test"})
    post_id = save_res.json()["id"]

    res = await client.get(f"/api/posts/{post_id}")
    assert res.status_code == 200
    assert res.json()["id"] == post_id


async def test_get_post_404(client):
    res = await client.get("/api/posts/999")
    assert res.status_code == 404


async def test_delete_post(client):
    save_res = await client.post("/api/posts/save", json={"platform": "twitter", "content": "To delete"})
    post_id = save_res.json()["id"]

    res = await client.delete(f"/api/posts/{post_id}")
    assert res.status_code == 200

    res = await client.get(f"/api/posts/{post_id}")
    assert res.status_code == 404


async def test_publish_post_stub(client):
    save_res = await client.post("/api/posts/save", json={"platform": "twitter", "content": "Publish me"})
    post_id = save_res.json()["id"]

    res = await client.post("/api/posts/publish", json={"post_id": post_id})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "published"
    assert data["platform_post_id"] is not None


async def test_schedule_post(client):
    save_res = await client.post("/api/posts/save", json={"platform": "twitter", "content": "Schedule me"})
    post_id = save_res.json()["id"]

    res = await client.post("/api/posts/schedule", json={
        "post_id": post_id,
        "scheduled_at": "2099-12-31T23:59:00",
    })
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "scheduled"


async def test_generate_endpoint(client):
    mock_result = {"content": "AI is amazing!", "hashtags": ["#AI"]}
    with patch("backend.app.grok_service.generate_twitter_post", new_callable=AsyncMock, return_value=mock_result):
        res = await client.post("/api/generate", json={
            "topic": "AI",
            "platform": "twitter",
            "tone": "professional",
        })
        assert res.status_code == 200
        data = res.json()
        assert data["content"] == "AI is amazing!"


async def test_generate_thread_endpoint(client):
    mock_result = {"tweets": ["1/ First", "2/ Second"], "hashtags": ["#AI"]}
    with patch("backend.app.grok_service.generate_thread", new_callable=AsyncMock, return_value=mock_result):
        res = await client.post("/api/generate/thread", json={
            "topic": "AI",
            "num_tweets": 2,
            "tone": "informative",
        })
        assert res.status_code == 200
        data = res.json()
        assert len(data["tweets"]) == 2


async def test_analytics_summary_empty(client):
    res = await client.get("/api/analytics/summary")
    assert res.status_code == 200
    data = res.json()
    assert data["total_posts"] == 0
    assert data["total_impressions"] == 0
