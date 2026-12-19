"""
The one reader this Fovea belongs to. There is no sign-in: whoever can reach the app is
the reader. Their row holds the preferred speed and owns every document.

- ensure_reader: creates the reader on a new database. Run at startup. Commits.
- get_reader: the reader; a FastAPI dependency for every route that touches their data.
"""

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models import User

_READER = select(User).order_by(User.id).limit(1)


def ensure_reader(db: Session) -> User:
    reader = db.scalar(_READER)
    if reader is None:
        reader = User(preferred_wpm=get_settings().default_wpm)
        db.add(reader)
        db.commit()
        db.refresh(reader)
    return reader


def get_reader(db: Session = Depends(get_db)) -> User:
    return db.scalars(_READER).one()
