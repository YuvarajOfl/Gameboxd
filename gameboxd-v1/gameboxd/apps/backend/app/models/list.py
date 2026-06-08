import uuid
from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base, UUIDMixin, TimestampMixin


class GameList(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "lists"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    is_ranked: Mapped[bool] = mapped_column(Boolean, default=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True)
    items_count: Mapped[int] = mapped_column(Integer, default=0)

    user = relationship("User")
    items = relationship("ListItem", back_populates="game_list", order_by="ListItem.rank", cascade="all, delete-orphan")


class ListItem(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "list_items"

    list_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("lists.id"), nullable=False, index=True)
    game_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("games.id"), nullable=False)
    rank: Mapped[int] = mapped_column(Integer, default=0)
    note: Mapped[str | None] = mapped_column(Text)

    game_list = relationship("GameList", back_populates="items")
    game = relationship("Game")
