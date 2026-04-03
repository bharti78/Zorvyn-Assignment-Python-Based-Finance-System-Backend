from datetime import date
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import extract, func
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.transaction import (
    CategoryBreakdownItem,
    MonthlyTotalItem,
    SummaryResponse,
    SummaryTotals,
    TransactionCreate,
    TransactionType,
    TransactionUpdate,
)


def list_transactions(
    db: Session,
    *,
    type_filter: str | None = None,
    category: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    skip: int = 0,
    limit: int = 50,
) -> tuple[list[Transaction], int]:
    query = db.query(Transaction)

    if type_filter:
        query = query.filter(Transaction.type == type_filter)
    if category:
        query = query.filter(func.lower(Transaction.category) == category.strip().lower())
    if start_date:
        query = query.filter(Transaction.transaction_date >= start_date)
    if end_date:
        query = query.filter(Transaction.transaction_date <= end_date)

    total = query.count()
    items = (
        query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return items, total


def get_transaction(db: Session, transaction_id: int) -> Transaction:
    transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not transaction:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found.")
    return transaction


def create_transaction(db: Session, payload: TransactionCreate, user: User) -> Transaction:
    transaction = Transaction(**payload.model_dump(), created_by_id=user.id)
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


def update_transaction(db: Session, transaction: Transaction, payload: TransactionUpdate) -> Transaction:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(transaction, field, value)
    db.commit()
    db.refresh(transaction)
    return transaction


def delete_transaction(db: Session, transaction: Transaction) -> None:
    db.delete(transaction)
    db.commit()


def build_summary(
    db: Session,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
) -> SummaryResponse:
    filtered_query = db.query(Transaction)
    if start_date:
        filtered_query = filtered_query.filter(Transaction.transaction_date >= start_date)
    if end_date:
        filtered_query = filtered_query.filter(Transaction.transaction_date <= end_date)

    totals_rows = (
        filtered_query.with_entities(Transaction.type, func.coalesce(func.sum(Transaction.amount), 0))
        .group_by(Transaction.type)
        .all()
    )
    totals_map = {row[0]: Decimal(str(row[1])) for row in totals_rows}
    total_income = totals_map.get(TransactionType.income.value, Decimal("0.00"))
    total_expenses = totals_map.get(TransactionType.expense.value, Decimal("0.00"))

    category_rows = (
        filtered_query.with_entities(
            Transaction.category,
            Transaction.type,
            func.coalesce(func.sum(Transaction.amount), 0).label("total_amount"),
        )
        .group_by(Transaction.category, Transaction.type)
        .order_by(func.sum(Transaction.amount).desc())
        .all()
    )
    category_breakdown = [
        CategoryBreakdownItem(
            category=row.category,
            type=row.type,
            total_amount=Decimal(str(row.total_amount)),
        )
        for row in category_rows
    ]

    monthly_rows = (
        filtered_query.with_entities(
            extract("year", Transaction.transaction_date).label("year"),
            extract("month", Transaction.transaction_date).label("month"),
            Transaction.type.label("type"),
            func.coalesce(func.sum(Transaction.amount), 0).label("total_amount"),
        )
        .group_by("year", "month", "type")
        .order_by("year", "month")
        .all()
    )

    monthly_index: dict[str, dict[str, Decimal]] = {}
    for row in monthly_rows:
        month_key = f"{int(row.year):04d}-{int(row.month):02d}"
        monthly_index.setdefault(
            month_key,
            {"income": Decimal("0.00"), "expenses": Decimal("0.00")},
        )
        if row.type == TransactionType.income.value:
            monthly_index[month_key]["income"] = Decimal(str(row.total_amount))
        else:
            monthly_index[month_key]["expenses"] = Decimal(str(row.total_amount))

    monthly_totals = [
        MonthlyTotalItem(
            month=month,
            income=values["income"],
            expenses=values["expenses"],
            net=values["income"] - values["expenses"],
        )
        for month, values in sorted(monthly_index.items())
    ]

    recent_activity = (
        filtered_query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).limit(5).all()
    )

    return SummaryResponse(
        totals=SummaryTotals(
            total_income=total_income,
            total_expenses=total_expenses,
            current_balance=total_income - total_expenses,
        ),
        category_breakdown=category_breakdown,
        monthly_totals=monthly_totals,
        recent_activity=recent_activity,
    )
