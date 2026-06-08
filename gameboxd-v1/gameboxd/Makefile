.PHONY: install dev migrate seed-demo seed-rawg test lint

install:
	cd apps/frontend && npm install
	cd apps/backend && pip install -e .

dev-frontend:
	cd apps/frontend && npm run dev

dev-backend:
	cd apps/backend && uvicorn app.main:app --reload --port 8000

dev:
	docker compose up postgres redis -d
	@echo "Postgres + Redis started. Now run make dev-frontend and make dev-backend in separate terminals."

migrate:
	cd apps/backend && alembic upgrade head

seed-demo:
	cd apps/backend && python -m scripts.seed_demo

seed-rawg:
	cd apps/backend && python -m scripts.seed_games

test:
	cd apps/backend && pytest tests/ -v

lint:
	cd apps/backend && ruff check .
	cd apps/frontend && npm run lint

docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f
