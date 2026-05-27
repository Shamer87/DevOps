from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import get_settings


class Mongo:
    client: AsyncIOMotorClient | None = None
    database: AsyncIOMotorDatabase | None = None


mongo = Mongo()


async def connect_to_mongo() -> None:
    settings = get_settings()
    mongo.client = AsyncIOMotorClient(settings.mongo_url)
    mongo.database = mongo.client[settings.mongo_db]
    await mongo.database.command("ping")


async def close_mongo_connection() -> None:
    if mongo.client:
        mongo.client.close()
    mongo.client = None
    mongo.database = None


def get_database() -> AsyncIOMotorDatabase:
    if mongo.database is None:
        raise RuntimeError("MongoDB connection is not initialized")
    return mongo.database


@asynccontextmanager
async def lifespan_context() -> AsyncIterator[None]:
    await connect_to_mongo()
    try:
        yield
    finally:
        await close_mongo_connection()
