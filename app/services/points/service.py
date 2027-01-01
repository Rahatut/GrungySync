"""Deterministic points: fixed values, daily caps, one award per unique key."""
from datetime import timedelta
from sqlalchemy import func, select, text
from sqlalchemy.orm import Mapped, mapped_column as col
from app.core.db import Base, now

RULES = {"post": (10, 3), "comment": (3, 5), "liked": (2, 10), "daily": (5, 1)}  # points, per-day cap

class Event(Base):
    __tablename__ = "point_events"
    key: Mapped[str] = col(primary_key=True)
    user_id: Mapped[int] = col(index=True)
    space_id: Mapped[int]
    reason: Mapped[str]
    points: Mapped[int]
    day: Mapped[str]

def award(db, uid, space_id, reason, ref):
    day = (now() + timedelta(hours=6)).date().isoformat()  # Dhaka day
    key = f"{reason}:{ref}"
    points, cap = RULES[reason]
    if db.bind.dialect.name == "postgresql":  # one award at a time per user
        db.execute(text("SELECT pg_advisory_xact_lock(:u)"), {"u": uid})
    used = db.scalar(select(func.count()).select_from(Event).where(
        Event.user_id == uid, Event.reason == reason, Event.day == day))
    if used < cap and not db.get(Event, key):
        db.add(Event(key=key, user_id=uid, space_id=space_id, reason=reason, points=points, day=day))
        db.flush()

def activity(db, uid, space_id, reason, ref):
    award(db, uid, space_id, reason, ref)
    day = (now() + timedelta(hours=6)).date()
    award(db, uid, space_id, "daily", f"{uid}:{day}")

def total(db, uid):
    return db.scalar(select(func.coalesce(func.sum(Event.points), 0)).where(Event.user_id == uid))

def leaderboard(db, space_id):
    s = func.sum(Event.points)
    return db.execute(select(Event.user_id, s).where(Event.space_id == space_id)
                      .group_by(Event.user_id).order_by(s.desc()).limit(10)).all()
