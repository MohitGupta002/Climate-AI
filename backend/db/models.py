"""
SQLAlchemy ORM models for User, ChatLog, and ChatSession.
Supports registered users (persistent chat history) and anonymous sessions.
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime,
    Float, Boolean, ForeignKey
)
from sqlalchemy.orm import relationship
from db.database import Base


class User(Base):
    """Registered users — can save and retrieve chat history."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    preferred_language = Column(String(5), default="auto")  # en | hi | auto
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    chat_sessions = relationship("ChatSession", back_populates="user", lazy="select")

    def __repr__(self):
        return f"<User id={self.id} username={self.username}>"


class ChatSession(Base):
    """
    A chat session — belongs to a registered user OR is anonymous (user_id=None).
    Anonymous sessions are not persisted across browser refreshes.
    """
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # None = anonymous
    city = Column(String(100), nullable=True)
    language = Column(String(5), default="en")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatLog", back_populates="session", lazy="select",
                            order_by="ChatLog.created_at")

    def __repr__(self):
        return f"<ChatSession id={self.id} user_id={self.user_id}>"


class ChatLog(Base):
    """Individual message pairs (user question + AI answer) within a session."""
    __tablename__ = "chat_logs"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), ForeignKey("chat_sessions.session_id"), index=True)
    user_message = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=False)
    detected_language = Column(String(5), nullable=True)   # en | hi
    city = Column(String(100), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    risk_level = Column(String(20), nullable=True)
    llm_model = Column(String(50), nullable=True)
    response_time_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    session = relationship("ChatSession", back_populates="messages")

    def __repr__(self):
        return f"<ChatLog id={self.id} session={self.session_id}>"
