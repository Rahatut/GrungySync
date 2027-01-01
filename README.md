# GrungySync
Run: `pip install -r requirements.txt && uvicorn app.main:app --reload` → localhost:8000
Deploy: push to GitHub, then Render → New → Blueprint.
Each folder in app/services owns its tables and routes; others call its service.py. Splitting one out later means swapping those calls for HTTP.
