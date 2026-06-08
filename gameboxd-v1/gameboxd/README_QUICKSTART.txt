============================================================
  GAMEBOXD - HOW TO RUN
============================================================

EASIEST WAY (frontend only, works right now):
----------------------------------------------
1. Make sure Node.js is installed
   Download from: https://nodejs.org  (click the LTS button)

2. Double-click START_FRONTEND.bat

3. Wait 2-3 minutes for packages to download (first time only)

4. Open your browser and go to:
   http://localhost:3000

That's it. The app runs with demo data built in.


FULL STACK (backend + real database):
--------------------------------------
You need Docker Desktop installed: https://docker.com

Open Command Prompt and run these one by one:

  Step 1 - Start database:
  docker compose up postgres redis -d

  Step 2 - Setup backend:
  cd apps\backend
  python -m venv .venv
  .venv\Scripts\activate
  pip install -e .
  alembic upgrade head
  python -m scripts.seed_demo

  Step 3 - Start backend:
  uvicorn app.main:app --reload --port 8000

  Step 4 - Start frontend (new window):
  cd apps\frontend
  npm install
  npm run dev

  Step 5 - Open browser:
  http://localhost:3000

  Login with: demo@gameboxd.com / demo1234


WHAT "REM" MEANS:
-----------------
REM is a Windows comment - lines starting with REM are
ignored and just explain what the next command does.
You do NOT type the REM lines - skip them.

============================================================
