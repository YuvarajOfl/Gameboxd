import uuid
from sqlalchemy import Float, ForeignKey, Integer, String, Table, Text, Column
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base, UUIDMixin, TimestampMixin

# Junction tables
game_genres = Table("game_genres", Base.metadata,
    Column("game_id", UUID(as_uuid=True), ForeignKey("games.id"), primary_key=True),
    Column("genre_id", UUID(as_uuid=True), ForeignKey("genres.id"), primary_key=True),
)
game_platforms = Table("game_platforms", Base.metadata,
    Column("game_id", UUID(as_uuid=True), ForeignKey("games.id"), primary_key=True),
    Column("platform_id", UUID(as_uuid=True), ForeignKey("platforms.id"), primary_key=True),
)


class Game(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "games"

    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    rawg_id: Mapped[str | None] = mapped_column(String(100), unique=True, index=True)
    igdb_id: Mapped[str | None] = mapped_column(String(100), unique=True, index=True)
    cover_url: Mapped[str | None] = mapped_column(String(500))
    hero_url: Mapped[str | None] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(Text)
    release_year: Mapped[int | None] = mapped_column(Integer)
    avg_rating: Mapped[float] = mapped_column(Float, default=0.0)
    total_reviews: Mapped[int] = mapped_column(Integer, default=0)
    total_played: Mapped[int] = mapped_column(Integer, default=0)

    genres = relationship("Genre", secondary=game_genres, back_populates="games")
    platforms = relationship("Platform", secondary=game_platforms, back_populates="games")
    reviews = relationship("Review", back_populates="game", lazy="dynamic")


class Genre(Base, UUIDMixin):
    __tablename__ = "genres"
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    games = relationship("Game", secondary=game_genres, back_populates="genres")


class Platform(Base, UUIDMixin):
    __tablename__ = "platforms"
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    games = relationship("Game", secondary=game_platforms, back_populates="platforms")
