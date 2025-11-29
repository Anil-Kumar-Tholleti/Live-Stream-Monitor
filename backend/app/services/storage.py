from __future__ import annotations

from typing import List, Optional

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from .. import models
from ..schemas import RecordCreate


class StorageService:
    def __init__(self, session_factory) -> None:
        self.session_factory = session_factory

    def create_record(self, payload: RecordCreate) -> models.Record:
        with self.session_factory() as session:
            record = models.Record(**payload.dict())
            session.add(record)
            session.commit()
            session.refresh(record)
            return record

    def list_records(self, limit: int = 50) -> List[models.Record]:
        with self.session_factory() as session:
            stmt = select(models.Record).order_by(desc(models.Record.id)).limit(limit)
            result = session.execute(stmt)
            return [row[0] for row in result.fetchall()]

    def get_record(self, record_id: int) -> Optional[models.Record]:
        with self.session_factory() as session:
            return session.get(models.Record, record_id)

    def count_records(self) -> int:
        with self.session_factory() as session:
            return session.execute(select(func.count(models.Record.id))).scalar_one()

