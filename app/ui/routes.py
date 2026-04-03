from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.api.dependencies import db_dependency
from app.models.user import User
from app.schemas.user import UserRole
from app.services.transactions import build_summary, list_transactions
from app.services.users import list_users

templates = Jinja2Templates(directory="app/templates")
router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def dashboard(
    request: Request,
    as_user: str = Query(default="admin_user"),
    db: Session = Depends(db_dependency),
):
    users = list_users(db)
    active_user = next((user for user in users if user.username == as_user), None)
    if active_user is None:
        active_user = next(user for user in users if user.username == "admin_user")

    transactions, total_transactions = list_transactions(db, limit=6)
    summary = build_summary(db)
    admin_user_count = sum(1 for user in users if user.role == UserRole.admin.value)

    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "active_user": active_user,
            "users": users,
            "summary": summary,
            "transactions": transactions,
            "total_transactions": total_transactions,
            "admin_user_count": admin_user_count,
            "total_user_count": len(users),
        },
    )
