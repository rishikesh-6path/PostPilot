import os
import logging
import uuid
import httpx

logger = logging.getLogger(__name__)

LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
LINKEDIN_PERSON_URN = os.getenv("LINKEDIN_PERSON_URN", "")
LINKEDIN_API_BASE = "https://api.linkedin.com"


class LinkedInService:
    def __init__(self):
        self.stub_mode = not LINKEDIN_ACCESS_TOKEN
        self.access_token = LINKEDIN_ACCESS_TOKEN
        self.person_urn = LINKEDIN_PERSON_URN

        if self.stub_mode:
            logger.warning("LinkedIn API keys not configured — running in stub mode")

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0",
            "LinkedIn-Version": "202401",
        }

    async def create_post(self, content: str) -> str:
        if self.stub_mode:
            fake_urn = f"urn:li:share:stub_{uuid.uuid4().hex[:12]}"
            logger.info("STUB: Would create LinkedIn post, returning fake URN: %s", fake_urn)
            return fake_urn

        payload = {
            "author": f"urn:li:person:{self.person_urn}",
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": content},
                    "shareMediaCategory": "NONE",
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
            },
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{LINKEDIN_API_BASE}/rest/posts",
                headers=self._headers(),
                json=payload,
            )
            response.raise_for_status()
            post_urn = response.headers.get("x-restli-id", response.json().get("id", ""))
            logger.info("Created LinkedIn post: %s", post_urn)
            return post_urn

    async def get_post_metrics(self, post_urn: str) -> dict:
        if self.stub_mode:
            logger.info("STUB: Returning mock metrics for LinkedIn post %s", post_urn)
            return {
                "impressions": 320,
                "likes": 25,
                "reposts": 5,
                "comments": 8,
                "clicks": 15,
            }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{LINKEDIN_API_BASE}/rest/organizationalEntityShareStatistics",
                headers=self._headers(),
                params={"q": "organizationalEntity", "shares": post_urn},
            )
            response.raise_for_status()
            data = response.json()
            stats = data.get("elements", [{}])[0].get("totalShareStatistics", {})
            return {
                "impressions": stats.get("impressionCount", 0),
                "likes": stats.get("likeCount", 0),
                "reposts": stats.get("shareCount", 0),
                "comments": stats.get("commentCount", 0),
                "clicks": stats.get("clickCount", 0),
            }


linkedin_service = LinkedInService()
