import json
import pytest
from unittest.mock import AsyncMock, patch
from backend.services.grok_service import GrokService


@pytest.fixture
def grok():
    return GrokService()


def mock_response(data: dict) -> str:
    return json.dumps(data)


@pytest.mark.asyncio
async def test_generate_twitter_post(grok):
    response_data = {"content": "AI is transforming healthcare!", "hashtags": ["#AI", "#Health"]}
    with patch.object(grok, "_call_grok", new_callable=AsyncMock, return_value=json.dumps(response_data)):
        result = await grok.generate_twitter_post("AI in healthcare", "professional")
        assert result["content"] == "AI is transforming healthcare!"
        assert "#AI" in result["hashtags"]


@pytest.mark.asyncio
async def test_generate_linkedin_post(grok):
    response_data = {"content": "Here's why AI matters...", "hashtags": ["#AI", "#Healthcare", "#Innovation"]}
    with patch.object(grok, "_call_grok", new_callable=AsyncMock, return_value=json.dumps(response_data)):
        result = await grok.generate_linkedin_post("AI in healthcare", "professional")
        assert len(result["content"]) > 0
        assert len(result["hashtags"]) >= 1


@pytest.mark.asyncio
async def test_generate_cross_platform(grok):
    response_data = {
        "twitter": {"content": "Short tweet", "hashtags": ["#AI"]},
        "linkedin": {"content": "Longer LinkedIn post", "hashtags": ["#AI", "#Tech"]},
    }
    with patch.object(grok, "_call_grok", new_callable=AsyncMock, return_value=json.dumps(response_data)):
        result = await grok.generate_cross_platform("AI", "casual")
        assert "twitter" in result
        assert "linkedin" in result


@pytest.mark.asyncio
async def test_generate_thread(grok):
    response_data = {"tweets": ["1/ First", "2/ Second", "3/ Third"], "hashtags": ["#AI"]}
    with patch.object(grok, "_call_grok", new_callable=AsyncMock, return_value=json.dumps(response_data)):
        result = await grok.generate_thread("AI", 3, "informative")
        assert len(result["tweets"]) == 3


@pytest.mark.asyncio
async def test_repurpose_content(grok):
    response_data = {"content": "Repurposed content here", "hashtags": ["#Tech"]}
    with patch.object(grok, "_call_grok", new_callable=AsyncMock, return_value=json.dumps(response_data)):
        result = await grok.repurpose_content("Original tweet", "twitter", "linkedin")
        assert result["content"] == "Repurposed content here"


@pytest.mark.asyncio
async def test_suggest_content_calendar(grok):
    response_data = {
        "days": [
            {"date": "Day 1", "topic": "AI Basics", "platform": "twitter", "content_idea": "Tweet about AI"},
            {"date": "Day 2", "topic": "ML Deep Dive", "platform": "linkedin", "content_idea": "LinkedIn post"},
        ]
    }
    with patch.object(grok, "_call_grok", new_callable=AsyncMock, return_value=json.dumps(response_data)):
        result = await grok.suggest_content_calendar("Tech", 2)
        assert len(result["days"]) == 2


@pytest.mark.asyncio
async def test_parse_json_with_code_block(grok):
    raw = '```json\n{"content": "test"}\n```'
    result = grok._parse_json(raw)
    assert result["content"] == "test"


@pytest.mark.asyncio
async def test_retry_on_server_error(grok):
    import httpx

    call_count = 0

    async def mock_post(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            resp = httpx.Response(500, text="Server Error")
            resp.request = httpx.Request("POST", "https://api.x.ai/v1/chat/completions")
            return resp
        resp = httpx.Response(
            200,
            json={"choices": [{"message": {"content": '{"content": "ok"}'}}]},
        )
        resp.request = httpx.Request("POST", "https://api.x.ai/v1/chat/completions")
        return resp

    with patch("httpx.AsyncClient.post", side_effect=mock_post):
        result = await grok._call_grok("system", "user")
        assert "ok" in result
        assert call_count == 3
