from enum import Enum
from typing import Dict, Optional
import uuid
from pydantic import BaseModel, Field


class TransactionType(str, Enum):
    EXPENSE = "EXPENSE"
    INCOME = "INCOME"
    LENT = "LENT"
    BORROWED = "BORROWED"


class PaymentMode(str, Enum):
    UPI = "UPI"
    CASH = "CASH"
    CARD = "Card/Bank"


class TransactionCreate(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    amount: float
    type: TransactionType
    category: str
    sub_category: Optional[str] = None
    sub_detail: Optional[str] = None
    custom_reason: Optional[str] = None
    counterparty: Optional[str] = None
    location: Optional[str] = None
    payment_mode: PaymentMode = PaymentMode.UPI
    date: str
    is_settled: bool = False


class TransactionRecord(BaseModel):
    id: str
    amount: float
    type: TransactionType
    category: str
    sub_category: Optional[str] = None
    sub_detail: Optional[str] = None
    custom_reason: Optional[str] = None
    counterparty: Optional[str] = None
    location: Optional[str] = None
    payment_mode: PaymentMode
    date: str
    created_at: str
    is_synced: bool
    is_settled: bool = False
    running_balance: float = 0.0


class CategoryRecord(BaseModel):
    id: str
    name: str
    is_default: bool
    is_active: bool
    updated_at: str


class MonthlyHealthReport(BaseModel):
    month: str
    total_income: float
    total_expense: float
    total_lent: float
    total_borrowed: float
    monthly_net_savings: float
    quarterly_net_savings: float
    overall_cumulative_savings: float
    budget_cap: float
    effective_budget_cap: float
    rollover_buffer: float
    budget_used_percentage: float
    safe_daily_spend: float
    days_remaining: int
    category_breakdown: Dict[str, float]
    payment_mode_distribution: Dict[str, float]
