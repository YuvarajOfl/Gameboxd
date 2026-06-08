"""
Demo seed — inserts 20 hardcoded games + 2 demo users.
No API key required. Good for local development.
Run: python -m scripts.seed_demo
"""
import asyncio
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://gameboxd:gameboxd@localhost:5432/gameboxd")

DEMO_GAMES = [
    {"title":"Elden Ring",        "year":2022, "rating":4.8, "reviews":12400, "played":84000, "genres":["Action RPG","Soulslike"], "platforms":["PC","PlayStation 5","Xbox Series X"]},
    {"title":"Hades",             "year":2020, "rating":4.8, "reviews":9800,  "played":62000, "genres":["Roguelike","Action"],     "platforms":["PC","Nintendo Switch"]},
    {"title":"Hollow Knight",     "year":2017, "rating":4.7, "reviews":8200,  "played":55000, "genres":["Metroidvania","Indie"],   "platforms":["PC","Nintendo Switch"]},
    {"title":"Celeste",           "year":2018, "rating":4.6, "reviews":7100,  "played":48000, "genres":["Platformer","Indie"],     "platforms":["PC","Nintendo Switch"]},
    {"title":"Disco Elysium",     "year":2019, "rating":4.7, "reviews":6800,  "played":41000, "genres":["RPG","Adventure"],        "platforms":["PC"]},
    {"title":"God of War",        "year":2022, "rating":4.6, "reviews":7400,  "played":52000, "genres":["Action","Adventure"],     "platforms":["PC","PlayStation 5"]},
    {"title":"The Witcher 3",     "year":2015, "rating":4.6, "reviews":14000, "played":91000, "genres":["RPG","Open World"],       "platforms":["PC","PlayStation 5","Xbox Series X"]},
    {"title":"Red Dead Redemption 2","year":2018,"rating":4.7,"reviews":11200,"played":78000, "genres":["Open World","Action"],    "platforms":["PC","PlayStation 5"]},
    {"title":"Sekiro",            "year":2019, "rating":4.5, "reviews":6200,  "played":43000, "genres":["Action","Soulslike"],     "platforms":["PC","PlayStation 5"]},
    {"title":"Baldur's Gate 3",  "year":2023, "rating":4.9, "reviews":18000, "played":96000, "genres":["RPG","Turn-Based"],       "platforms":["PC","PlayStation 5"]},
    {"title":"Ori and the Will of the Wisps","year":2020,"rating":4.5,"reviews":4100,"played":32000,"genres":["Platformer","Metroidvania"],"platforms":["PC","Xbox Series X"]},
    {"title":"Cuphead",           "year":2017, "rating":4.4, "reviews":5800,  "played":39000, "genres":["Run and Gun","Indie"],    "platforms":["PC","Nintendo Switch"]},
    {"title":"Stardew Valley",    "year":2016, "rating":4.6, "reviews":9200,  "played":68000, "genres":["Simulation","RPG"],       "platforms":["PC","Nintendo Switch"]},
    {"title":"Dead Cells",        "year":2018, "rating":4.4, "reviews":4900,  "played":36000, "genres":["Roguelike","Action"],     "platforms":["PC","Nintendo Switch"]},
    {"title":"Outer Wilds",       "year":2019, "rating":4.7, "reviews":5600,  "played":38000, "genres":["Adventure","Exploration"],"platforms":["PC","Xbox Series X"]},
    {"title":"Returnal",          "year":2021, "rating":4.3, "reviews":3800,  "played":28000, "genres":["Roguelike","Shooter"],    "platforms":["PC","PlayStation 5"]},
    {"title":"Control",           "year":2019, "rating":4.2, "reviews":5100,  "played":34000, "genres":["Action","Adventure"],     "platforms":["PC","PlayStation 5"]},
    {"title":"Spiritfarer",       "year":2020, "rating":4.3, "reviews":3200,  "played":24000, "genres":["Indie","Management"],     "platforms":["PC","Nintendo Switch"]},
    {"title":"Tunic",             "year":2022, "rating":4.4, "reviews":2900,  "played":21000, "genres":["Action","Adventure"],     "platforms":["PC","Xbox Series X"]},
    {"title":"Sifu",              "year":2022, "rating":4.2, "reviews":3600,  "played":26000, "genres":["Action","Fighting"],      "platforms":["PC","PlayStation 5"]},
]

import re
def slugify(t):
    return re.sub(r"[^a-z0-9]+","-",t.lower()).strip("-")


async def seed():
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
    from sqlalchemy import select

    # Import ALL models so SQLAlchemy can resolve all relationships
    from app.models.user import User
    from app.models.game import Game, Genre, Platform
    from app.models.review import Review
    from app.core.security import hash_password

    engine = create_async_engine(DATABASE_URL, echo=False)
    SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

    async with SessionLocal() as db:
        # Demo users
        for udata in [
            {"username":"demo", "email":"demo@gameboxd.com", "password":"demo1234"},
            {"username":"ekramer","email":"ekramer@gameboxd.com","password":"demo1234"},
        ]:
            existing = await db.execute(select(User).where(User.email == udata["email"]))
            if not existing.scalar_one_or_none():
                db.add(User(username=udata["username"], email=udata["email"],
                            hashed_password=hash_password(udata["password"]), is_verified=True))
        await db.commit()
        print("✓ Demo users created (email: demo@gameboxd.com / password: demo1234)")

        # Games
        for gdata in DEMO_GAMES:
            slug = slugify(gdata["title"])
            existing = await db.execute(select(Game).where(Game.slug == slug))
            game = existing.scalar_one_or_none()
            if not game:
                game = Game(
                    slug=slug, title=gdata["title"],
                    release_year=gdata["year"], avg_rating=gdata["rating"],
                    total_reviews=gdata["reviews"], total_played=gdata["played"],
                )
                db.add(game)
                await db.flush()

            for gname in gdata["genres"]:
                gslug = slugify(gname)
                res = await db.execute(select(Genre).where(Genre.slug == gslug))
                genre = res.scalar_one_or_none()
                if not genre:
                    genre = Genre(name=gname, slug=gslug)
                    db.add(genre)
                    await db.flush()
                if genre not in game.genres:
                    game.genres.append(genre)

            for pname in gdata["platforms"]:
                pslug = slugify(pname)
                res = await db.execute(select(Platform).where(Platform.slug == pslug))
                plat = res.scalar_one_or_none()
                if not plat:
                    plat = Platform(name=pname, slug=pslug)
                    db.add(plat)
                    await db.flush()
                if plat not in game.platforms:
                    game.platforms.append(plat)

        await db.commit()
        print(f"✓ {len(DEMO_GAMES)} demo games seeded")
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(seed())