from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Mapped, mapped_column as col
from app.core.db import Base, now

class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = col(primary_key=True)
    space_id: Mapped[int] = col(index=True)
    author_id: Mapped[int]
    title: Mapped[str]
    body: Mapped[str]
    created: Mapped[datetime] = col(default=now)

class Like(Base):
    __tablename__ = "likes"
    post_id: Mapped[int] = col(primary_key=True)
    user_id: Mapped[int] = col(primary_key=True)
    created: Mapped[datetime] = col(default=now)

class Comment(Base):
    __tablename__ = "comments"
    id: Mapped[int] = col(primary_key=True)
    post_id: Mapped[int] = col(index=True)
    author_id: Mapped[int]
    body: Mapped[str]
    created: Mapped[datetime] = col(default=now)

def recent(db, space_ids, limit=300):
    return db.scalars(select(Post).where(Post.space_id.in_(space_ids)).order_by(Post.created.desc()).limit(limit)).all()

def reactions(db, post_ids):
    likes = db.scalars(select(Like).where(Like.post_id.in_(post_ids))).all()
    comments = db.scalars(select(Comment).where(Comment.post_id.in_(post_ids)).order_by(Comment.id)).all()
    return likes, comments

def history(db, uid, since):
    """(post, weight) for everything the user liked or commented on."""
    out = []
    for model, field, weight in ((Like, Like.user_id, 1), (Comment, Comment.author_id, 2)):
        q = select(Post).join(model, model.post_id == Post.id).where(field == uid, model.created >= since)
        out += [(p, weight) for p in db.scalars(q)]
    return out
