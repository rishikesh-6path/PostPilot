import pytest
from backend.services.linkedin_service import LinkedInService


@pytest.fixture
def linkedin():
    service = LinkedInService()
    service.stub_mode = True
    return service


@pytest.mark.asyncio
async def test_create_post_stub(linkedin):
    urn = await linkedin.create_post("Test LinkedIn post content")
    assert "urn:li:share:stub_" in urn


@pytest.mark.asyncio
async def test_get_post_metrics_stub(linkedin):
    metrics = await linkedin.get_post_metrics("urn:li:share:stub_123")
    assert "impressions" in metrics
    assert "likes" in metrics
    assert "reposts" in metrics
    assert "comments" in metrics
    assert metrics["impressions"] > 0
