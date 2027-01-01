from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from app.core.db import get_db
from app.core.security import current_user, hash_password, token, verify
from app.services.points import service as points
from .service import Follow, User

router = APIRouter()

class Creds(BaseModel):
    username: str = Field(min_length=3, max_length=24, pattern=r"^\w+$")
    password: str = Field(min_length=8, max_length=72)

@router.post("/signup")
def signup(c: Creds, db=Depends(get_db)):
    name = c.username.lower()
    if db.scalar(select(User).where(User.username == name)):
        raise HTTPException(409, "That username is taken")
    user = User(username=name, password=hash_password(c.password))
    db.add(user); db.commit()
    return {"token": token(user.id)}

@router.post("/login")
def login(c: Creds, db=Depends(get_db)):
    user = db.scalar(select(User).where(User.username == c.username.lower()))
    if not user or not verify(c.password, user.password):
        raise HTTPException(401, "Wrong username or password")
    return {"token": token(user.id)}

@router.get("/me")
def me(uid=Depends(current_user), db=Depends(get_db)):
    return {"id": uid, "username": db.get(User, uid).username, "points": points.total(db, uid)}

@router.post("/users/{other}/follow")
def follow(other: int, uid=Depends(current_user), db=Depends(get_db)):
    if other == uid or not db.get(User, other):
        raise HTTPException(400, "Can't follow that user")
    row = db.get(Follow, (uid, other))
    db.delete(row) if row else db.add(Follow(follower=uid, followed=other))
    db.commit()
    return {"following": not row}
