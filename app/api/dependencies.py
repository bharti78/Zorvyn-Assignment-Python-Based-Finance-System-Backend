from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.services.auth import get_current_user, get_request_user_header


def db_dependency() -> Generator[Session, None, None]:
    yield from get_db()


def current_user_dependency(
    db: Session = Depends(db_dependency),
    x_user: str | None = Depends(get_request_user_header),
) -> User:
    return get_current_user(db, x_user)
