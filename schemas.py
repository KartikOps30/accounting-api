from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import date
from models import InvoiceStatus, TransactionType


# ─── Invoice Item Schemas ────────────────────────────────────────────────────

class InvoiceItemBase(BaseModel):
    description: str
    quantity: float = Field(gt=0)
    unit_price: float = Field(gt=0)


class InvoiceItemCreate(InvoiceItemBase):
    pass


class InvoiceItemOut(InvoiceItemBase):
    id: int
    total: float

    class Config:
        from_attributes = True


# ─── Invoice Schemas ─────────────────────────────────────────────────────────

class InvoiceCreate(BaseModel):
    invoice_number: str
    client_name: str
    client_email: Optional[str] = None
    issue_date: date
    due_date: date
    status: InvoiceStatus = InvoiceStatus.draft
    notes: Optional[str] = None
    items: List[InvoiceItemCreate] = []


class InvoiceUpdate(BaseModel):
    client_name: Optional[str] = None
    client_email: Optional[str] = None
    due_date: Optional[date] = None
    status: Optional[InvoiceStatus] = None
    notes: Optional[str] = None


class InvoiceOut(BaseModel):
    id: int
    invoice_number: str
    client_name: str
    client_email: Optional[str]
    issue_date: date
    due_date: date
    status: InvoiceStatus
    notes: Optional[str]
    items: List[InvoiceItemOut] = []
    total_amount: float = 0.0

    class Config:
        from_attributes = True


# ─── Transaction Schemas ──────────────────────────────────────────────────────

class TransactionCreate(BaseModel):
    date: date
    type: TransactionType
    category: str
    amount: float = Field(gt=0)
    description: Optional[str] = None
    reference: Optional[str] = None


class TransactionUpdate(BaseModel):
    category: Optional[str] = None
    amount: Optional[float] = Field(default=None, gt=0)
    description: Optional[str] = None
    reference: Optional[str] = None


class TransactionOut(BaseModel):
    id: int
    date: date
    type: TransactionType
    category: str
    amount: float
    description: Optional[str]
    reference: Optional[str]

    class Config:
        from_attributes = True


# ─── Summary Schema ───────────────────────────────────────────────────────────

class FinancialSummary(BaseModel):
    total_income: float
    total_expenses: float
    net_balance: float
    total_invoices: int
    paid_invoices: int
    pending_invoices: int
    overdue_invoices: int
    total_invoiced_amount: float
