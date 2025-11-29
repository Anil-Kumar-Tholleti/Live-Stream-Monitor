from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app import models
from backend.app.database import Base
from backend.app.schemas import RecordCreate
from backend.app.services.storage import StorageService


def test_storage_create_and_list(tmp_path):
    db_path = tmp_path / "test.db"
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(bind=engine)
    storage = StorageService(Session)

    payload = RecordCreate(
        session_id="abc",
        timestamp="2025-11-28T10:30:00Z",
        video_start="10:30:00",
        video_end="10:31:00",
        audio_path="chunk.wav",
        transcript="hello world",
        summary="hello",
        transcript_ms=1000,
        summary_ms=400,
    )
    record = storage.create_record(payload)
    assert record.id == 1

    records = storage.list_records()
    assert len(records) == 1
    assert records[0].summary == "hello"

