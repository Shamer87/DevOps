from abc import ABC, abstractmethod
from datetime import datetime, timezone

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.schemas import NoteCreate, NoteOut, NoteUpdate


class NoteRepository(ABC):
    @abstractmethod
    async def create(self, payload: NoteCreate) -> NoteOut:
        raise NotImplementedError

    @abstractmethod
    async def list(self) -> list[NoteOut]:
        raise NotImplementedError

    @abstractmethod
    async def get(self, note_id: str) -> NoteOut | None:
        raise NotImplementedError

    @abstractmethod
    async def update(self, note_id: str, payload: NoteUpdate) -> NoteOut | None:
        raise NotImplementedError

    @abstractmethod
    async def delete(self, note_id: str) -> bool:
        raise NotImplementedError


class MongoNoteRepository(NoteRepository):
    def __init__(self, database: AsyncIOMotorDatabase) -> None:
        self.collection = database["notes"]

    async def create(self, payload: NoteCreate) -> NoteOut:
        now = datetime.now(timezone.utc)
        document = {
            "title": payload.title,
            "content": payload.content,
            "created_at": now,
            "updated_at": now,
        }
        result = await self.collection.insert_one(document)
        document["_id"] = result.inserted_id
        return self._to_note(document)

    async def list(self) -> list[NoteOut]:
        cursor = self.collection.find().sort("created_at", -1)
        return [self._to_note(document) async for document in cursor]

    async def get(self, note_id: str) -> NoteOut | None:
        object_id = self._parse_object_id(note_id)
        if object_id is None:
            return None
        document = await self.collection.find_one({"_id": object_id})
        return self._to_note(document) if document else None

    async def update(self, note_id: str, payload: NoteUpdate) -> NoteOut | None:
        object_id = self._parse_object_id(note_id)
        if object_id is None:
            return None

        update_data = payload.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get(note_id)

        update_data["updated_at"] = datetime.now(timezone.utc)
        document = await self.collection.find_one_and_update(
            {"_id": object_id},
            {"$set": update_data},
            return_document=True,
        )
        return self._to_note(document) if document else None

    async def delete(self, note_id: str) -> bool:
        object_id = self._parse_object_id(note_id)
        if object_id is None:
            return False
        result = await self.collection.delete_one({"_id": object_id})
        return result.deleted_count == 1

    @staticmethod
    def _parse_object_id(note_id: str) -> ObjectId | None:
        if not ObjectId.is_valid(note_id):
            return None
        return ObjectId(note_id)

    @staticmethod
    def _to_note(document: dict) -> NoteOut:
        return NoteOut(
            id=str(document["_id"]),
            title=document["title"],
            content=document["content"],
            created_at=document["created_at"],
            updated_at=document["updated_at"],
        )
