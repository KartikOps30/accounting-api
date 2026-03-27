from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from models import Invoice, InvoiceItem, InvoiceStatus
from schemas import InvoiceCreate, InvoiceUpdate, InvoiceOut

router = APIRouter(prefix="/invoices", tags=["Invoices"])


def calc_total(invoice: Invoice) -> float:
    return sum(item.quantity * item.unit_price for item in invoice.items)


@router.post("/", response_model=InvoiceOut, status_code=status.HTTP_201_CREATED)
def create_invoice(data: InvoiceCreate, db: Session = Depends(get_db)):
    # Check duplicate invoice number
    existing = db.query(Invoice).filter(Invoice.invoice_number == data.invoice_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="Invoice number already exists.")

    invoice = Invoice(
        invoice_number=data.invoice_number,
        client_name=data.client_name,
        client_email=data.client_email,
        issue_date=data.issue_date,
        due_date=data.due_date,
        status=data.status,
        notes=data.notes,
    )
    db.add(invoice)
    db.flush()  # get invoice.id before adding items

    for item_data in data.items:
        item = InvoiceItem(invoice_id=invoice.id, **item_data.model_dump())
        db.add(item)

    db.commit()
    db.refresh(invoice)
    result = InvoiceOut.model_validate(invoice)
    result.total_amount = calc_total(invoice)
    return result


@router.get("/", response_model=List[InvoiceOut])
def list_invoices(
    status: Optional[InvoiceStatus] = None,
    client_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Invoice)
    if status:
        query = query.filter(Invoice.status == status)
    if client_name:
        query = query.filter(Invoice.client_name.ilike(f"%{client_name}%"))

    invoices = query.all()
    results = []
    for inv in invoices:
        out = InvoiceOut.model_validate(inv)
        out.total_amount = calc_total(inv)
        results.append(out)
    return results


@router.get("/{invoice_id}", response_model=InvoiceOut)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found.")
    result = InvoiceOut.model_validate(invoice)
    result.total_amount = calc_total(invoice)
    return result


@router.patch("/{invoice_id}", response_model=InvoiceOut)
def update_invoice(invoice_id: int, data: InvoiceUpdate, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found.")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(invoice, field, value)

    db.commit()
    db.refresh(invoice)
    result = InvoiceOut.model_validate(invoice)
    result.total_amount = calc_total(invoice)
    return result


@router.delete("/{invoice_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_invoice(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found.")
    db.delete(invoice)
    db.commit()
