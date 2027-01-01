# GrungySync
Run: `pip install -r requirements.txt && uvicorn app.main:app --reload` → localhost:8000
Deploy: push to GitHub, then Render → New → Blueprint.
Each folder in app/services owns its tables and routes; others call its service.py. Splitting one out later means swapping those calls for HTTP.
Tests: `pip install -r requirements-dev.txt && python -m pytest` (set TEST_DATABASE_URL to a throwaway Postgres to include the parallel test; tests drop all tables).
