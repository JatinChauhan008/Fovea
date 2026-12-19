"""
The reader's profile: the speed they prefer.

Docs: ./architecture.md
"""

from fastapi import APIRouter, Depends

from app.models import User
from app.queries.users import get_reader
from app.schemas import ProfileOut

router = APIRouter(tags=["profile"])


@router.get("/profile", response_model=ProfileOut)
def profile(user: User = Depends(get_reader)) -> ProfileOut:
    """The reader's preferred speed, for time estimates and new documents."""
    return ProfileOut.model_validate(user)
