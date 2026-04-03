from fastapi import Header, HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserRole


def get_current_user(db: Session, x_user: str | None) -> User:
    if not x_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User header. Use one of: admin_user, analyst_user, viewer_user.",
        )

    user = db.query(User).filter(User.username == x_user).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unknown user supplied in X-User header.",
        )
    return user


def require_role(user: User, allowed_roles: set[UserRole]) -> None:
    if user.role not in {role.value for role in allowed_roles}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Role '{user.role}' does not have permission for this action.",
        )


def get_request_user_header(x_user: str | None = Header(default=None)) -> str | None:
    return x_user
