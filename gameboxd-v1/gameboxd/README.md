# 🎮 Gameboxd

> Track every game you've played. Review, discover, and connect with fellow gamers.

Gameboxd is a full-stack social platform for video game enthusiasts — built like Letterboxd, but for games.

---

## ⚡ Quick Start (Frontend only — no backend needed)

```bash
cd apps/frontend
npm install
npm run dev
```

Open **http://localhost:3000** — full UI with mock data, zero config.

---

## 🏗 Full Stack Setup

### Prerequisites
- Node.js 20+ → https://nodejs.org
- Python 3.12+ → https://python.org
- Docker Desktop → https://docker.com/products/docker-desktop

### 1. Environment
```bash
cp .env.example .env
# Edit .env — minimum required:
# DATABASE_URL, REDIS_URL, JWT_SECRET
```

### 2. Start database + cache
```bash
docker compose up postgres redis -d
```

### 3. Backend
```bash
cd apps/backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
alembic upgrade head        # creates all tables
python -m scripts.seed_demo # loads 20 games + 2 demo users
uvicorn app.main:app --reload --port 8000
```

### 4. Frontend
```bash
cd apps/frontend
npm install
npm run dev
```

### 5. Open
- **App:** http://localhost:3000
- **API docs:** http://localhost:8000/docs
- **Demo login:** demo@gameboxd.com / demo1234

---

## 🗄 Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 15, TypeScript, Tailwind CSS, Framer Motion |
| Backend | FastAPI, Python 3.12, SQLAlchemy 2.0 async |
| Database | PostgreSQL 16 |
| Cache | Redis |
| Auth | JWT + OAuth2 (Google, GitHub) |
| Background jobs | Celery + Redis |
| Storage | Cloudinary |
| Game data | RAWG API, IGDB API |
| DevOps | Docker Compose, GitHub Actions, Terraform |

---

## 📁 Project Structure

```
gameboxd/
├── apps/
│   ├── frontend/                 # Next.js 15 app
│   │   └── src/
│   │       ├── app/              # App Router pages
│   │       ├── components/       # UI components
│   │       ├── lib/              # API client, stores, utils
│   │       ├── styles/           # Global CSS + design tokens
│   │       └── types/            # TypeScript types
│   └── backend/                  # FastAPI app
│       ├── app/
│       │   ├── api/v1/routes/    # All API endpoints
│       │   ├── core/             # Config, security, deps
│       │   ├── db/               # Database session + base
│       │   ├── models/           # SQLAlchemy ORM models
│       │   ├── repositories/     # Data access layer
│       │   ├── schemas/          # Pydantic schemas
│       │   ├── services/         # Business logic
│       │   └── workers/          # Celery tasks
│       ├── alembic/              # Database migrations
│       └── scripts/              # Seed scripts
├── services/
│   └── recommendation/           # ML microservice
├── infrastructure/
│   ├── docker/                   # Nginx config
│   └── terraform/                # IaC
├── .github/workflows/            # CI/CD pipelines
├── docker-compose.yml
├── Makefile                      # Common commands
└── .env.example
```

---

## 🎮 Pages

| Page | Route | Description |
|---|---|---|
| Landing | `/` | Hero, features, trending shelves |
| Login | `/login` | Email + Google OAuth |
| Register | `/register` | Account creation |
| Home feed | `/home` | Personalized feed + recommendations |
| Explore | `/explore` | Browse + filter all games |
| Search | `/search` | Live search |
| Game detail | `/game/[slug]` | Reviews, rating, tabs, similar games |
| Profile | `/profile/[username]` | Stats, diary, lists, reviews |
| Diary | `/diary` | Personal play log |
| Lists | `/lists` | Curated game lists |
| Notifications | `/notifications` | Activity notifications |
| Settings | `/settings` | Profile + preferences |

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login (returns JWT) |
| POST | `/api/v1/auth/refresh` | Refresh token |
| GET | `/api/v1/games` | List/search games |
| GET | `/api/v1/games/{slug}` | Game detail |
| POST | `/api/v1/games/{id}/rate` | Rate a game |
| GET | `/api/v1/reviews` | List reviews |
| POST | `/api/v1/reviews` | Write a review |
| POST | `/api/v1/reviews/{id}/like` | Like a review |
| GET | `/api/v1/diary` | Get diary entries |
| POST | `/api/v1/diary` | Log a game session |
| GET | `/api/v1/lists` | Get user lists |
| POST | `/api/v1/lists` | Create a list |
| GET | `/api/v1/activity/feed` | Social feed |
| GET | `/api/v1/recommendations` | Game recommendations |
| GET | `/api/v1/users/{username}` | User profile |
| POST | `/api/v1/users/{id}/follow` | Follow a user |

Full interactive docs at **http://localhost:8000/docs**

---

## 🌱 Seeding Game Data

**Option A — Demo data (no API key):**
```bash
cd apps/backend
python -m scripts.seed_demo
```
Loads 20 curated games + 2 demo users.

**Option B — RAWG API (real data):**
```bash
# Get free key at https://rawg.io/apidocs
echo "RAWG_API_KEY=your_key_here" >> .env
python -m scripts.seed_games
```
Loads 400+ real games with covers, ratings, genres.

---

## 🚀 Deployment

**Frontend → Vercel:**
```bash
cd apps/frontend
npx vercel --prod
```

**Backend → Render:**
1. Connect GitHub repo on render.com
2. Set environment variables
3. Build command: `pip install -e .`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

**Database → Neon (free PostgreSQL):**
1. Create project at neon.tech
2. Copy connection string to `DATABASE_URL` in Render env vars

---

## 🧪 Development Commands

```bash
make dev          # Start postgres + redis via Docker
make dev-backend  # Start FastAPI server
make dev-frontend # Start Next.js dev server
make migrate      # Run alembic migrations
make seed-demo    # Load demo data
make test         # Run backend tests
make lint         # Lint frontend + backend
make docker-up    # Start everything via Docker Compose
```

---

## 📊 Completion Status

- [x] Segment 1 — Architecture, ER diagram, monorepo scaffold
- [x] Segment 2 — Design system, landing page, component library
- [x] Segment 3 — Game detail page, review system, profile, all pages
- [x] Segment 4 — Backend completion, migrations, seeders, Celery
- [ ] Segment 5 — Real-time notifications (WebSocket)
- [ ] Segment 6 — Full ML recommendation engine
- [ ] Segment 7 — Admin dashboard
- [ ] Segment 8 — Production deployment + monitoring
