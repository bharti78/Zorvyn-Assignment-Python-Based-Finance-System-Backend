from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserRole


def seed_data(db: Session, *, include_sample_transactions: bool = False) -> None:
    if db.query(User).count() == 0:
        users = [
            User(username="viewer_user", full_name="Val Viewer", role=UserRole.viewer.value),
            User(username="analyst_user", full_name="Anya Analyst", role=UserRole.analyst.value),
            User(username="admin_user", full_name="Ada Admin", role=UserRole.admin.value),
        ]
        db.add_all(users)
        db.commit()
    if not include_sample_transactions:
        return

    from datetime import date
    from decimal import Decimal

    from app.models.transaction import Transaction
    from app.schemas.transaction import TransactionType

    if db.query(Transaction).count() > 0:
        return

    admin = db.query(User).filter(User.username == "admin_user").one()
    transactions = [
        Transaction(
            amount=Decimal("5200.00"),
            type=TransactionType.income.value,
            category="Salary",
            transaction_date=date(2026, 1, 5),
            notes="January salary",
            created_by_id=admin.id,
        ),
        Transaction(
            amount=Decimal("180.75"),
            type=TransactionType.expense.value,
            category="Groceries",
            transaction_date=date(2026, 1, 7),
            notes="Weekly groceries",
            created_by_id=admin.id,
        ),
        Transaction(
            amount=Decimal("95.00"),
            type=TransactionType.expense.value,
            category="Transport",
            transaction_date=date(2026, 1, 10),
            notes="Monthly transit pass",
            created_by_id=admin.id,
        ),
        Transaction(
            amount=Decimal("5400.00"),
            type=TransactionType.income.value,
            category="Salary",
            transaction_date=date(2026, 2, 5),
            notes="February salary",
            created_by_id=admin.id,
        ),
        Transaction(
            amount=Decimal("450.00"),
            type=TransactionType.expense.value,
            category="Rent",
            transaction_date=date(2026, 2, 1),
            notes="Apartment rent",
            created_by_id=admin.id,
        ),
        Transaction(
            amount=Decimal("210.40"),
            type=TransactionType.expense.value,
            category="Utilities",
            transaction_date=date(2026, 2, 14),
            notes="Electricity and internet",
            created_by_id=admin.id,
        ),
        Transaction(
            amount=Decimal("800.00"),
            type=TransactionType.income.value,
            category="Freelance",
            transaction_date=date(2026, 3, 12),
            notes="API consulting work",
            created_by_id=admin.id,
        ),
        Transaction(
            amount=Decimal("120.20"),
            type=TransactionType.expense.value,
            category="Entertainment",
            transaction_date=date(2026, 3, 18),
            notes="Concert tickets",
            created_by_id=admin.id,
        ),
    ]
    db.add_all(transactions)
    db.commit()
