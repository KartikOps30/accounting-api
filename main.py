from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import engine, get_db
import models
from models import Invoice, InvoiceStatus, Transaction, TransactionType
from schemas import FinancialSummary
from routers import invoices, transactions

# Create all tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Accounting API",
    description="A REST API for managing invoices and transactions.",
    version="1.0.0"
)

# Register routers
app.include_router(invoices.router)
app.include_router(transactions.router)


@app.get("/", tags=["Health"])
def root():
    return {"message": "Accounting API is running 🚀", "docs": "/docs"}


@app.get("/summary", response_model=FinancialSummary, tags=["Summary"])
def get_financial_summary(db: Session = Depends(get_db)):
    """Get a full financial overview — income, expenses, invoice stats."""

    # Transaction totals
    income = db.query(func.sum(Transaction.amount)).filter(
        Transaction.type == TransactionType.income
    ).scalar() or 0.0

    expenses = db.query(func.sum(Transaction.amount)).filter(
        Transaction.type == TransactionType.expense
    ).scalar() or 0.0

    # Invoice counts
    total_invoices = db.query(func.count(Invoice.id)).scalar() or 0
    paid = db.query(func.count(Invoice.id)).filter(Invoice.status == InvoiceStatus.paid).scalar() or 0
    pending = db.query(func.count(Invoice.id)).filter(Invoice.status == InvoiceStatus.sent).scalar() or 0
    overdue = db.query(func.count(Invoice.id)).filter(Invoice.status == InvoiceStatus.overdue).scalar() or 0

    # Total invoiced amount (from all items)
    invoiced_amount = 0.0
    for invoice in db.query(Invoice).all():
        for item in invoice.items:
            invoiced_amount += item.quantity * item.unit_price

    return FinancialSummary(
        total_income=round(income, 2),
        total_expenses=round(expenses, 2),
        net_balance=round(income - expenses, 2),
        total_invoices=total_invoices,
        paid_invoices=paid,
        pending_invoices=pending,
        overdue_invoices=overdue,
        total_invoiced_amount=round(invoiced_amount, 2),
    )
