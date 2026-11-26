"""Universal SQL HistoryStore adapter using SQLAlchemy (SQLite, PostgreSQL, MySQL, SQL Server)."""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy import Column, DateTime, Integer, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Session

from config import settings
from stores.history_base import HistoryStore


class _Base(DeclarativeBase):
    pass


class _SessionRow(_Base):
    __tablename__ = "rag_sessions"
    session_id = Column(String(64), primary_key=True)
    sector = Column(String(128), default="all")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class _MessageRow(_Base):
    __tablename__ = "rag_messages"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), index=True, nullable=False)
    role = Column(String(32), nullable=False)
    content = Column(Text, nullable=False)
    sector = Column(String(128), default="all")
    sources_json = Column(Text, default="[]")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class _UploadLogRow(_Base):
    __tablename__ = "rag_upload_logs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)
    sector = Column(String(255), nullable=False)
    chunk_count = Column(Integer, default=0)
    uploaded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class SQLHistoryStore(HistoryStore):
    """HistoryStore backed by any SQLAlchemy-compatible database."""

    def __init__(self, db_url: str | None = None) -> None:
        url = db_url or settings.HISTORY_DB_URL
        if url.startswith("sqlite:///"):
            db_file = Path(url.replace("sqlite:///", "", 1))
            db_file.parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(url, future=True)

    def ensure_indexes(self) -> None:
        _Base.metadata.create_all(self.engine)

    def create_session(self, sector: str = "all", session_id: str | None = None) -> str:
        sid = session_id or str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        with Session(self.engine) as db:
            row = db.get(_SessionRow, sid)
            if row:
                row.updated_at = now
                row.sector = sector
            else:
                db.add(_SessionRow(session_id=sid, sector=sector, created_at=now, updated_at=now))
            db.commit()
        return sid

    def save_message(
        self,
        session_id: str,
        role: str,
        content: str,
        sources: list[dict[str, Any]] | None = None,
        sector: str = "all",
    ) -> str:
        now = datetime.now(timezone.utc)
        with Session(self.engine) as db:
            row = _MessageRow(
                session_id=session_id,
                role=role,
                content=content,
                sector=sector,
                sources_json=json.dumps(sources or []),
                created_at=now,
            )
            db.add(row)
            sess = db.get(_SessionRow, session_id)
            if sess:
                sess.updated_at = now
            db.commit()
            return str(row.id)

    def get_session_history(self, session_id: str, limit: int = 50) -> list[dict[str, Any]]:
        with Session(self.engine) as db:
            stmt = (
                select(_MessageRow)
                .where(_MessageRow.session_id == session_id)
                .order_by(_MessageRow.id.asc())
                .limit(limit)
            )
            rows = db.scalars(stmt).all()
            return [
                {
                    "role": r.role,
                    "content": r.content,
                    "sector": r.sector,
                    "sources": json.loads(r.sources_json or "[]"),
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                }
                for r in rows
            ]

    def log_upload(self, filename: str, sector: str, chunk_count: int) -> str:
        with Session(self.engine) as db:
            row = _UploadLogRow(filename=filename, sector=sector, chunk_count=chunk_count)
            db.add(row)
            db.commit()
            return str(row.id)

    def delete_session_data(self, session_id: str) -> None:
        with Session(self.engine) as db:
            db.query(_MessageRow).filter(_MessageRow.session_id == session_id).delete()
            db.query(_SessionRow).filter(_SessionRow.session_id == session_id).delete()
            db.commit()
