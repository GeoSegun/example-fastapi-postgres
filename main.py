import os
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Annotated, Generator

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import DateTime, Integer, String, create_engine, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


def normalise_database_url(url: str) -> str:
    """Turn the postgres:// URI from the dashboard into a SQLAlchemy URL."""
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


APP_VERSION = "v2"
DATABASE_URL = normalise_database_url(os.environ["DATABASE_URL"])

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Note(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    body: Mapped[str] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()")
    )


class NoteIn(BaseModel):
    body: str = Field(min_length=1, max_length=500)


class NoteOut(NoteIn):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Demo shortcut. Use a migration tool such as Alembic once the schema changes.
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Notes API", lifespan=lifespan)


@app.get("/")
def root():
    return {
        "name": "Notes API",
        "docs": "/docs",
        "health": "/health",
        "version": APP_VERSION,
    }


def get_session() -> Generator[Session, None, None]:
    with SessionLocal() as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


@app.get("/health")
def health(session: SessionDep):
    session.execute(text("select 1"))
    return {"status": "ok"}


@app.get("/version")
def version():
    return {"version": APP_VERSION}


@app.get("/notes", response_model=list[NoteOut])
def list_notes(session: SessionDep):
    return session.scalars(select(Note).order_by(Note.id)).all()


@app.get("/notes/{note_id}", response_model=NoteOut)
def get_note(note_id: int, session: SessionDep):
    note = session.get(Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@app.post("/notes", response_model=NoteOut, status_code=201)
def create_note(note: NoteIn, session: SessionDep):
    row = Note(body=note.body)
    session.add(row)
    session.commit()
    session.refresh(row)
    return row
