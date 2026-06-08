"""
RAWG API Game Seeder
Run: python -m scripts.seed_games
Requires: RAWG_API_KEY in .env
"""
import asyncio
import os
import re
import httpx
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://gameboxd:gameboxd@localhost:5432/gameboxd")
RAWG_API_KEY = os.getenv("RAWG_API_KEY", "")
RAWG_BASE    = "https://api.rawg.io/api"

# ── Import ALL models so SQLAlchemy resolves all relationships ──
import app.models.user
import app.models.game
import app.models.review
import app.models.diary
import app.models.social
import app.models.list
import app.models.activity

from app.models.game import Game, Genre, Platform

engine = create_async_engine(DATABASE_URL, echo=False)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


def slugify(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


async def fetch_games(page: int = 1, page_size: int = 40) -> list:
    params = {
        "key": RAWG_API_KEY,
        "page": page,
        "page_size": page_size,
        "ordering": "-rating",
        "metacritic": "70,100",
    }
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(f"{RAWG_BASE}/games", params=params)
        r.raise_for_status()
        return r.json().get("results", [])


async def upsert_game(db: AsyncSession, raw: dict) -> None:
    slug = slugify(raw.get("name", ""))
    if not slug:
        return

    # Load game WITH relationships eagerly to avoid MissingGreenlet error
    existing = await db.execute(
        select(Game)
        .options(selectinload(Game.genres), selectinload(Game.platforms))
        .where(Game.slug == slug)
    )
    game = existing.scalar_one_or_none()

    release_year = None
    released = raw.get("released", "")
    if released and len(released) >= 4:
        try:
            release_year = int(released[:4])
        except ValueError:
            pass

    cover_url = raw.get("background_image")

    if not game:
        game = Game(
            slug=slug,
            title=raw.get("name", ""),
            rawg_id=str(raw.get("id", "")),
            cover_url=cover_url,
            release_year=release_year,
            avg_rating=round(float(raw.get("rating", 0)), 2),
            total_reviews=raw.get("reviews_count", 0),
            total_played=raw.get("added", 0),
        )
        db.add(game)
        await db.flush()
        # Reload with relationships after flush
        await db.refresh(game, ["genres", "platforms"])
    else:
        game.avg_rating = round(float(raw.get("rating", 0)), 2)
        game.total_reviews = raw.get("reviews_count", 0)
        game.total_played = raw.get("added", 0)
        if cover_url:
            game.cover_url = cover_url

    # Genres
    for g in raw.get("genres", []):
        genre_slug = slugify(g["name"])
        res = await db.execute(select(Genre).where(Genre.slug == genre_slug))
        genre = res.scalar_one_or_none()
        if not genre:
            genre = Genre(name=g["name"], slug=genre_slug)
            db.add(genre)
            await db.flush()
        if genre not in game.genres:
            game.genres.append(genre)

    # Platforms
    for p in raw.get("platforms", []):
        pname = p.get("platform", {}).get("name", "")
        pslug = slugify(pname)
        if not pslug:
            continue
        res = await db.execute(select(Platform).where(Platform.slug == pslug))
        platform = res.scalar_one_or_none()
        if not platform:
            platform = Platform(name=pname, slug=pslug)
            db.add(platform)
            await db.flush()
        if platform not in game.platforms:
            game.platforms.append(platform)

    await db.flush()


async def seed(pages: int = 10):
    if not RAWG_API_KEY:
        print("ERROR: RAWG_API_KEY not set in environment. Get a free key at https://rawg.io/apidocs")
        return

    print(f"Seeding games from RAWG API ({pages} pages x 40 = up to {pages*40} games)...")
    async with SessionLocal() as db:
        for page in range(1, pages + 1):
            print(f"  Fetching page {page}...")
            try:
                games = await fetch_games(page=page)
                for raw in games:
                    await upsert_game(db, raw)
                await db.commit()
                print(f"  ✓ Page {page}: {len(games)} games upserted")
            except Exception as e:
                await db.rollback()
                print(f"  ✗ Page {page} failed: {e}")

    await engine.dispose()
    print("Done! Refresh http://localhost:3000 to see real game covers.")


if __name__ == "__main__":
    asyncio.run(seed(pages=10))