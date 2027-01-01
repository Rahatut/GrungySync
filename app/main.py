from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.core.db import Base, engine
from app.services.auth.router import router as auth
from app.services.spaces.router import router as spaces
from app.services.posts.router import router as posts
from app.services.feed.router import router as feed

app = FastAPI(title="GrungySync")
for r in (auth, spaces, posts, feed):
    app.include_router(r, prefix="/api")
Base.metadata.create_all(engine)
app.mount("/", StaticFiles(directory="web", html=True))
