import os
import json
import logging
import httpx

logger = logging.getLogger(__name__)

GROK_API_KEY = os.getenv("GROK_API_KEY", "")
GROK_MODEL = os.getenv("GROK_MODEL", "grok-3")
GROK_BASE_URL = "https://api.x.ai/v1/chat/completions"


class GrokService:
    def __init__(self):
        self.api_key = GROK_API_KEY
        self.model = GROK_MODEL
        self.base_url = GROK_BASE_URL
        self.timeout = 30.0
        self.max_retries = 2

    async def _call_grok(self, system_prompt: str, user_prompt: str) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.7,
        }

        last_error = None
        for attempt in range(self.max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        self.base_url, headers=headers, json=payload
                    )
                    if response.status_code == 429:
                        logger.warning("Rate limited by Grok API, attempt %d", attempt + 1)
                        last_error = Exception(f"Rate limited: {response.text}")
                        continue
                    if response.status_code >= 500:
                        logger.warning("Grok API 5xx error, attempt %d", attempt + 1)
                        last_error = Exception(f"Server error {response.status_code}: {response.text}")
                        continue
                    response.raise_for_status()
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
            except httpx.TimeoutException as e:
                logger.warning("Grok API timeout, attempt %d", attempt + 1)
                last_error = e
            except httpx.HTTPStatusError as e:
                logger.error("Grok API HTTP error: %s", e)
                raise

        raise last_error or Exception("Grok API call failed after retries")

    def _parse_json(self, text: str) -> dict:
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            lines = lines[1:]  # Remove opening ```json
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            text = "\n".join(lines)
        return json.loads(text)

    async def generate_twitter_post(self, topic: str, tone: str = "professional") -> dict:
        system_prompt = (
            "You are a social media expert. Generate a Twitter/X post. "
            "Respond ONLY with valid JSON: {\"content\": \"...\", \"hashtags\": [\"#tag1\", \"#tag2\"]}\n"
            "Rules:\n"
            "- Content must be under 280 characters (excluding hashtags)\n"
            "- Include 1-3 relevant hashtags\n"
            "- Make it engaging and shareable"
        )
        user_prompt = f"Topic: {topic}\nTone: {tone}"
        raw = await self._call_grok(system_prompt, user_prompt)
        return self._parse_json(raw)

    async def generate_linkedin_post(self, topic: str, tone: str = "professional") -> dict:
        system_prompt = (
            "You are a LinkedIn content strategist. Generate a LinkedIn post. "
            "Respond ONLY with valid JSON: {\"content\": \"...\", \"hashtags\": [\"#tag1\", \"#tag2\"]}\n"
            "Rules:\n"
            "- Content should be 200-1300 characters, professional and insightful\n"
            "- Include 3-5 relevant hashtags\n"
            "- Use line breaks for readability\n"
            "- Start with a hook"
        )
        user_prompt = f"Topic: {topic}\nTone: {tone}"
        raw = await self._call_grok(system_prompt, user_prompt)
        return self._parse_json(raw)

    async def generate_cross_platform(self, topic: str, tone: str = "professional") -> dict:
        system_prompt = (
            "You are a social media expert. Generate content for both Twitter/X and LinkedIn. "
            "Respond ONLY with valid JSON:\n"
            "{\"twitter\": {\"content\": \"...\", \"hashtags\": [\"#tag1\"]}, "
            "\"linkedin\": {\"content\": \"...\", \"hashtags\": [\"#tag1\", \"#tag2\"]}}\n"
            "Rules:\n"
            "- Twitter content: under 280 characters, 1-3 hashtags, punchy\n"
            "- LinkedIn content: 200-1300 characters, 3-5 hashtags, professional\n"
            "- Adapt the message for each platform's audience"
        )
        user_prompt = f"Topic: {topic}\nTone: {tone}"
        raw = await self._call_grok(system_prompt, user_prompt)
        return self._parse_json(raw)

    async def generate_thread(self, topic: str, num_tweets: int = 5, tone: str = "informative") -> dict:
        system_prompt = (
            f"You are a Twitter/X thread expert. Generate a thread of exactly {num_tweets} tweets. "
            "Respond ONLY with valid JSON: {\"tweets\": [\"tweet1\", \"tweet2\", ...], \"hashtags\": [\"#tag\"]}\n"
            "Rules:\n"
            "- Each tweet must be under 280 characters\n"
            "- First tweet should hook the reader\n"
            "- Last tweet should have a call to action\n"
            "- Number each tweet (1/, 2/, etc.)"
        )
        user_prompt = f"Topic: {topic}\nTone: {tone}\nNumber of tweets: {num_tweets}"
        raw = await self._call_grok(system_prompt, user_prompt)
        return self._parse_json(raw)

    async def repurpose_content(self, content: str, source_platform: str, target_platform: str) -> dict:
        system_prompt = (
            f"You are a content repurposing expert. Convert {source_platform} content to {target_platform}. "
            "Respond ONLY with valid JSON: {\"content\": \"...\", \"hashtags\": [\"#tag1\"]}\n"
            "Rules:\n"
            f"- Adapt tone and length for {target_platform}\n"
            "- Twitter: under 280 chars, 1-3 hashtags\n"
            "- LinkedIn: 200-1300 chars, 3-5 hashtags, professional"
        )
        user_prompt = f"Original {source_platform} content:\n{content}"
        raw = await self._call_grok(system_prompt, user_prompt)
        return self._parse_json(raw)

    async def suggest_content_calendar(self, niche: str, days: int = 7) -> dict:
        system_prompt = (
            f"You are a content strategist. Create a {days}-day content calendar. "
            "Respond ONLY with valid JSON:\n"
            "{\"days\": [{\"date\": \"Day 1\", \"topic\": \"...\", \"platform\": \"twitter|linkedin\", "
            "\"content_idea\": \"...\"}]}\n"
            "Rules:\n"
            "- Alternate between platforms\n"
            "- Topics should be varied but relevant to the niche\n"
            "- Include specific content ideas, not just topics"
        )
        user_prompt = f"Niche: {niche}\nNumber of days: {days}"
        raw = await self._call_grok(system_prompt, user_prompt)
        return self._parse_json(raw)


grok_service = GrokService()
