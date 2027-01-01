from datetime import timedelta
from fastapi import APIRouter, Depends
from app.core.db import get_db, now
from app.core.security import current_user
from app.services.auth import service as auth
from app.services.posts import service as posts
from app.services.spaces import service as spaces
from .ranking import rank

router = APIRouter()

@router.get("/feed")
def feed(space_id: int | None = None, page: int = 0, uid=Depends(current_user), db=Depends(get_db)):
    mine = {s.id: s.name for s in spaces.mine(db, uid)}
    ids = [i for i in mine if space_id in (None, i)]
    items = posts.recent(db, ids)
    likes, comments = posts.reactions(db, [p.id for p in items])
    friends = auth.friends(db, uid)
    history = posts.history(db, uid, now() - timedelta(days=30))
    ranked = rank(items, history, friends, likes, comments, now())[max(page, 0) * 20:][:20]
    names = auth.names(db, [p.author_id for p in items] + [c.author_id for c in comments])
    return [{"id": p.id, "title": p.title, "body": p.body, "space": mine[p.space_id],
             "author": names[p.author_id], "author_id": p.author_id, "created": p.created.isoformat() + "Z",
             "mine": p.author_id == uid, "following": p.author_id in friends,
             "likes": sum(l.post_id == p.id for l in likes),
             "liked": any(l.post_id == p.id and l.user_id == uid for l in likes),
             "comments": [{"id": c.id, "author": names[c.author_id], "body": c.body}
                          for c in comments if c.post_id == p.id]} for p in ranked]
