import os
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

# Use in-memory DB for tests
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"

from backend.database.db import init_db, engine, Base  # noqa: E402
from backend.app import app  # noqa: E402


@pytest_asyncio.fixture
async def client():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
