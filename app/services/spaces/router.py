import secrets
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from app.core.db import get_db
from app.core.security import current_user
from app.services.auth import service as auth
from app.services.points import service as points
from .service import Member, Space, mine, require_member

router = APIRouter(prefix="/spaces")

class NewSpace(BaseModel):
    model_config = {"str_strip_whitespace": True}
    name: str = Field(min_length=2, max_length=40)

class Join(BaseModel):
    code: str

def out(s):
    return {"id": s.id, "name": s.name, "code": s.code}

@router.get("")
def list_spaces(uid=Depends(current_user), db=Depends(get_db)):
    return [out(s) for s in mine(db, uid)]

@router.post("")
def create(body: NewSpace, uid=Depends(current_user), db=Depends(get_db)):
    space = Space(name=body.name.strip(), code=secrets.token_urlsafe(6))
    db.add(space); db.flush()
    db.add(Member(space_id=space.id, user_id=uid)); db.commit()
    return out(space)

@router.post("/join")
def join(body: Join, uid=Depends(current_user), db=Depends(get_db)):
    space = db.scalar(select(Space).where(Space.code == body.code.strip()))
    if not space:
        raise HTTPException(404, "No space uses that code")
    db.merge(Member(space_id=space.id, user_id=uid)); db.commit()
    return out(space)

@router.get("/{space_id}/leaderboard")
def board(space_id: int, uid=Depends(current_user), db=Depends(get_db)):
    require_member(db, space_id, uid)
    rows = points.leaderboard(db, space_id)
    names = auth.names(db, [r[0] for r in rows])
    return [{"username": names[u], "points": p} for u, p in rows]
