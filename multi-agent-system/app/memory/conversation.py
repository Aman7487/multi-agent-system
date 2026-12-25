"""Conversation memory backed by Postgres, using a pooled async engine."""
import os
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, String, Text, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+asyncpg://postgres:postgres@postgres:5432/agentdb"
)

# Pool sized modestly for a local/demo deployment; tune for real traffic.
engine = create_async_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Message(Base):
    __tablename__ = "messages"

    id = Column(String, primary_key=True)
    session_id = Column(String, index=True, nullable=False)
    role = Column(String, nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    agent = Column(String, nullable=True)  # which specialist agent answered
    created_at = Column(DateTime, default=datetime.utcnow)


async def init_models() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def save_message(
    session_id: str, role: str, content: str, agent: Optional[str] = None
) -> None:
    import uuid

    async with SessionLocal() as session:  # type: AsyncSession
        msg = Message(
            id=str(uuid.uuid4()),
            session_id=session_id,
            role=role,
            content=content,
            agent=agent,
        )
        session.add(msg)
        await session.commit()


async def get_history(session_id: str, limit: int = 20) -> list[dict]:
    async with SessionLocal() as session:  # type: AsyncSession
        result = await session.execute(
            select(Message)
            .where(Message.session_id == session_id)
            .order_by(Message.created_at.asc())
            .limit(limit)
        )
        rows = result.scalars().all()
        return [{"role": r.role, "content": r.content, "agent": r.agent} for r in rows]
