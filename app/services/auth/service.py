from sqlalchemy import select
from sqlalchemy.orm import Mapped, mapped_column as col
from app.core.db import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = col(primary_key=True)
    username: Mapped[str] = col(unique=True)
    password: Mapped[str]

class Follow(Base):
    __tablename__ = "follows"
    follower: Mapped[int] = col(primary_key=True)
    followed: Mapped[int] = col(primary_key=True)

def names(db, ids):
    return dict(db.execute(select(User.id, User.username).where(User.id.in_(ids))).all())

def friends(db, uid):
    return set(db.scalars(select(Follow.followed).where(Follow.follower == uid)))
