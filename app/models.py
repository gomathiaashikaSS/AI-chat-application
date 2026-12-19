from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Float,
    ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ChatSession(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)

    api_key_hash = Column(String(64), index=True, nullable=False)

    total_tokens = Column(Integer, default=0)

    total_cost = Column(Float, default=0.0)

    created_at = Column(DateTime, default=utc_now)

    messages = relationship(
        "Message",
        back_populates="session",
        cascade="all, delete-orphan"
    )


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        Integer,
        ForeignKey("sessions.id"),
        nullable=False,
        index=True
    )

    api_key_hash = Column(String(64), index=True, nullable=False)

    role = Column(String(20), nullable=False)

    content = Column(Text, nullable=False)

    tokens = Column(Integer, default=0)

    cost = Column(Float, default=0.0)

    created_at = Column(DateTime, default=utc_now)

    session = relationship(
        "ChatSession",
        back_populates="messages"
    )