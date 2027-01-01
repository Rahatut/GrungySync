from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Mapped, mapped_column as col
from app.core.db import Base

class Space(Base):
    __tablename__ = "spaces"
    id: Mapped[int] = col(primary_key=True)
    name: Mapped[str]
    code: Mapped[str] = col(unique=True)

class Member(Base):
    __tablename__ = "members"
    space_id: Mapped[int] = col(primary_key=True)
    user_id: Mapped[int] = col(primary_key=True)

def mine(db, uid):
    return db.scalars(select(Space).join(Member, Member.space_id == Space.id).where(Member.user_id == uid)).all()

def require_member(db, space_id, uid):
    if not db.get(Member, (space_id, uid)):
        raise HTTPException(403, "Join this space first")
