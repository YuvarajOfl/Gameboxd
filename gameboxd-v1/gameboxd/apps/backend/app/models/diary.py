import uuid
from datetime import date
from sqlalchemy import Boolean, Date, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base, UUIDMixin, TimestampMixin


class DiaryEntry(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "diary_entries"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    game_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("games.id"), nullable=False)
    played_on: Mapped[date] = mapped_column(Date, nullable=False)
    hours_played: Mapped[int | None] = mapped_column(Integer)
    platform: Mapped[str | None] = mapped_column(String(100))
    is_replay: Mapped[bool] = mapped_column(Boolean, default=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    play_mode: Mapped[str] = mapped_column(String(20), default="solo")  # solo | co-op | multiplayer

    user = relationship("User", back_populates="diary_entries")
    game = relationship("Game")
