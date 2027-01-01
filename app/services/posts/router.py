from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.core.db import get_db
from app.core.security import current_user
from app.services.points import service as points
from app.services.spaces.service import require_member
from .service import Comment, Like, Post

router = APIRouter(prefix="/posts")

class NewPost(BaseModel):
    model_config = {"str_strip_whitespace": True}
    space_id: int
    title: str = Field("", max_length=100)
    body: str = Field(min_length=10, max_length=3000)

class NewComment(BaseModel):
    model_config = {"str_strip_whitespace": True}
    body: str = Field(min_length=2, max_length=500)

def visible(db, post_id, uid):
    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(404, "Post not found")
    require_member(db, post.space_id, uid)
    return post

@router.post("")
def create(b: NewPost, uid=Depends(current_user), db=Depends(get_db)):
    require_member(db, b.space_id, uid)
    post = Post(author_id=uid, **b.model_dump())
    db.add(post); db.flush()
    points.activity(db, uid, post.space_id, "post", post.id); db.commit()
    return {"id": post.id}

@router.post("/{post_id}/like")
def like(post_id: int, uid=Depends(current_user), db=Depends(get_db)):
    post = visible(db, post_id, uid)
    row = db.get(Like, (post_id, uid))
    if row:
        db.delete(row)
    else:
        db.add(Like(post_id=post_id, user_id=uid))
        if post.author_id != uid:
            points.award(db, post.author_id, post.space_id, "liked", f"{post_id}:{uid}")
    db.commit()
    return {"liked": not row}

@router.post("/{post_id}/comments")
def comment(post_id: int, b: NewComment, uid=Depends(current_user), db=Depends(get_db)):
    post = visible(db, post_id, uid)
    db.add(Comment(post_id=post_id, author_id=uid, body=b.body))
    if post.author_id != uid:  # once per post
        points.activity(db, uid, post.space_id, "comment", f"{post_id}:{uid}")
    db.commit()
    return {"ok": True}
