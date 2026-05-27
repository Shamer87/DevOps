from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database import get_database, lifespan_context
from app.repositories.notes import MongoNoteRepository, NoteRepository
from app.schemas import NoteCreate, NoteOut, NoteUpdate

settings = get_settings()
app = FastAPI(title=settings.app_name, lifespan=lambda app: lifespan_context())
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    return FileResponse("app/static/index.html")


def get_note_repository() -> NoteRepository:
    return MongoNoteRepository(get_database())


NoteRepositoryDependency = Annotated[NoteRepository, Depends(get_note_repository)]


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "api"}


@app.post("/notes", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
async def create_note(
    payload: NoteCreate,
    repository: NoteRepositoryDependency,
) -> NoteOut:
    return await repository.create(payload)


@app.get("/notes", response_model=list[NoteOut])
async def list_notes(
    repository: NoteRepositoryDependency,
) -> list[NoteOut]:
    return await repository.list()


@app.get("/notes/{note_id}", response_model=NoteOut)
async def get_note(
    note_id: str,
    repository: NoteRepositoryDependency,
) -> NoteOut:
    note = await repository.get(note_id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return note


@app.patch("/notes/{note_id}", response_model=NoteOut)
async def update_note(
    note_id: str,
    payload: NoteUpdate,
    repository: NoteRepositoryDependency,
) -> NoteOut:
    note = await repository.update(note_id, payload)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return note


@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: str,
    repository: NoteRepositoryDependency,
) -> None:
    deleted = await repository.delete(note_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
