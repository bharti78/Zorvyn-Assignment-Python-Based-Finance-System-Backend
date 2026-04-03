from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import current_user_dependency, db_dependency
from app.models.user import User
from app.schemas.transaction import (
    SummaryResponse,
    TransactionCreate,
    TransactionListResponse,
    TransactionRead,
    TransactionType,
    TransactionUpdate,
)
from app.schemas.user import UserCreate, UserRead, UserRole, UserUpdate
from app.services.auth import require_role
from app.services.transactions import (
    build_summary,
    create_transaction,
    delete_transaction,
    get_transaction,
    list_transactions,
    update_transaction,
)
from app.services.users import create_user, delete_user, get_user, list_users, update_user

router = APIRouter()


@router.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/users/me", response_model=UserRead)
def get_me(current_user: User = Depends(current_user_dependency)) -> User:
    return current_user


@router.get("/users", response_model=list[UserRead])
def get_users(
    db: Session = Depends(db_dependency),
    current_user: User = Depends(current_user_dependency),
) -> list[User]:
    require_role(current_user, {UserRole.admin})
    return list_users(db)


@router.get("/users/{user_id}", response_model=UserRead)
def get_user_by_id(
    user_id: int,
    db: Session = Depends(db_dependency),
    current_user: User = Depends(current_user_dependency),
) -> User:
    require_role(current_user, {UserRole.admin})
    return get_user(db, user_id)


@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user_endpoint(
    payload: UserCreate,
    db: Session = Depends(db_dependency),
    current_user: User = Depends(current_user_dependency),
) -> User:
    require_role(current_user, {UserRole.admin})
    return create_user(db, payload)


@router.put("/users/{user_id}", response_model=UserRead)
def update_user_endpoint(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(db_dependency),
    current_user: User = Depends(current_user_dependency),
) -> User:
    require_role(current_user, {UserRole.admin})
    user = get_user(db, user_id)
    return update_user(db, user, payload, current_user)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_endpoint(
    user_id: int,
    db: Session = Depends(db_dependency),
    current_user: User = Depends(current_user_dependency),
):
    require_role(current_user, {UserRole.admin})
    user = get_user(db, user_id)
    delete_user(db, user, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/transactions", response_model=TransactionListResponse)
def get_transactions(
    type: TransactionType | None = Query(default=None),
    category: str | None = Query(default=None, max_length=50),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(db_dependency),
    current_user: User = Depends(current_user_dependency),
) -> TransactionListResponse:
    require_role(current_user, {UserRole.viewer, UserRole.analyst, UserRole.admin})
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="start_date cannot be later than end_date.",
        )
    items, total = list_transactions(
        db,
        type_filter=type.value if type else None,
        category=category,
        start_date=start_date,
        end_date=end_date,
        skip=skip,
        limit=limit,
    )
    return TransactionListResponse(items=items, total=total)


@router.get("/transactions/{transaction_id}", response_model=TransactionRead)
def get_transaction_by_id(
    transaction_id: int,
    db: Session = Depends(db_dependency),
    current_user: User = Depends(current_user_dependency),
):
    require_role(current_user, {UserRole.viewer, UserRole.analyst, UserRole.admin})
    return get_transaction(db, transaction_id)


@router.post("/transactions", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
def create_transaction_endpoint(
    payload: TransactionCreate,
    db: Session = Depends(db_dependency),
    current_user: User = Depends(current_user_dependency),
):
    require_role(current_user, {UserRole.admin})
    return create_transaction(db, payload, current_user)


@router.put("/transactions/{transaction_id}", response_model=TransactionRead)
def update_transaction_endpoint(
    transaction_id: int,
    payload: TransactionUpdate,
    db: Session = Depends(db_dependency),
    current_user: User = Depends(current_user_dependency),
):
    require_role(current_user, {UserRole.admin})
    transaction = get_transaction(db, transaction_id)
    return update_transaction(db, transaction, payload)


@router.delete("/transactions/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction_endpoint(
    transaction_id: int,
    db: Session = Depends(db_dependency),
    current_user: User = Depends(current_user_dependency),
):
    require_role(current_user, {UserRole.admin})
    transaction = get_transaction(db, transaction_id)
    delete_transaction(db, transaction)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/analytics/summary", response_model=SummaryResponse)
def summary_endpoint(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(db_dependency),
    current_user: User = Depends(current_user_dependency),
) -> SummaryResponse:
    require_role(current_user, {UserRole.analyst, UserRole.admin, UserRole.viewer})
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="start_date cannot be later than end_date.",
        )
    return build_summary(db, start_date=start_date, end_date=end_date)
