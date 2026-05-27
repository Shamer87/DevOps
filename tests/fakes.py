from datetime import datetime, timezone
from uuid import uuid4

from app.repositories.notes import NoteRepository
from app.schemas import NoteCreate, NoteOut, NoteUpdate


class FakeNoteRepository(NoteRepository):
    def __init__(self) -> None:
        self.notes: dict[str, NoteOut] = {}

    async def create(self, payload: NoteCreate) -> NoteOut:
        now = datetime.now(timezone.utc)
        note = NoteOut(
            id=str(uuid4()),
            title=payload.title,
            content=payload.content,
            created_at=now,
            updated_at=now,
        )
        self.notes[note.id] = note
        return note

    async def list(self) -> list[NoteOut]:
        return list(self.notes.values())

    async def get(self, note_id: str) -> NoteOut | None:
        return self.notes.get(note_id)

    async def update(self, note_id: str, payload: NoteUpdate) -> NoteOut | None:
        note = self.notes.get(note_id)
        if note is None:
            return None

        updated = note.model_copy(
            update={
                "title": payload.title if payload.title is not None else note.title,
                "content": payload.content if payload.content is not None else note.content,
                "updated_at": datetime.now(timezone.utc),
            }
        )
        self.notes[note_id] = updated
        return updated

    async def delete(self, note_id: str) -> bool:
        return self.notes.pop(note_id, None) is not None
