from datetime import date, datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TransactionType(str, Enum):
    income = "income"
    expense = "expense"


class TransactionBase(BaseModel):
    amount: Decimal = Field(..., gt=0, decimal_places=2, max_digits=12)
    type: TransactionType
    category: str = Field(..., min_length=2, max_length=50)
    transaction_date: date
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("category")
    @classmethod
    def normalize_category(cls, value: str) -> str:
        category = value.strip()
        if not category:
            raise ValueError("category must not be blank")
        return category.title()

    @field_validator("notes")
    @classmethod
    def normalize_notes(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    amount: Decimal | None = Field(default=None, gt=0, decimal_places=2, max_digits=12)
    type: TransactionType | None = None
    category: str | None = Field(default=None, min_length=2, max_length=50)
    transaction_date: date | None = None
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("category")
    @classmethod
    def normalize_category(cls, value: str | None) -> str | None:
        if value is None:
            return None
        category = value.strip()
        if not category:
            raise ValueError("category must not be blank")
        return category.title()

    @field_validator("notes")
    @classmethod
    def normalize_notes(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None


class TransactionRead(TransactionBase):
    id: int
    created_at: datetime
    updated_at: datetime
    created_by_id: int

    model_config = ConfigDict(from_attributes=True)


class TransactionListResponse(BaseModel):
    items: list[TransactionRead]
    total: int


class SummaryTotals(BaseModel):
    total_income: Decimal
    total_expenses: Decimal
    current_balance: Decimal


class CategoryBreakdownItem(BaseModel):
    category: str
    type: TransactionType
    total_amount: Decimal


class MonthlyTotalItem(BaseModel):
    month: str
    income: Decimal
    expenses: Decimal
    net: Decimal


class RecentActivityItem(BaseModel):
    id: int
    amount: Decimal
    type: TransactionType
    category: str
    transaction_date: date
    notes: str | None

    model_config = ConfigDict(from_attributes=True)


class SummaryResponse(BaseModel):
    totals: SummaryTotals
    category_breakdown: list[CategoryBreakdownItem]
    monthly_totals: list[MonthlyTotalItem]
    recent_activity: list[RecentActivityItem]
