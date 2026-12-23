"""API routes: upload, invoices, match, tax-assist."""

import csv
import io
import os
import shutil
import uuid
from collections import defaultdict
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Invoice, PO, Receipt, TaxReport, Voucher
from app.schemas import (
    AnalyticsSummaryOut,
    InvoiceOut,
    MatchRequest,
    MatchResult,
    POCreate,
    POOut,
    ReceiptCreate,
    ReceiptOut,
    TaxAssistRequest,
    TaxReportOut,
    VendorSpendOut,
)

router = APIRouter()

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/health")
def api_health() -> dict:
    """API health check."""
    return {"status": "ok"}


@router.post("/upload-file")
def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> dict:
    """Accept a file upload; save to disk."""
    ext = Path(file.filename or "").suffix or ".bin"
    name = f"{uuid.uuid4().hex}{ext}"
    path = UPLOAD_DIR / name
    try:
        with path.open("wb") as f:
            shutil.copyfileobj(file.file, f)
    except OSError as e:
        raise HTTPException(status_code=500, detail=f"Save failed: {e}") from e
    return {"filename": file.filename, "saved_as": name, "path": str(path)}


@router.post("/upload-invoice", response_model=InvoiceOut)  # includes workflow_steps when present
def upload_invoice(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> InvoiceOut:
    """Upload invoice (PDF/image), run OCR + LLM extraction, store in DB."""
    ext = Path(file.filename or "").suffix or ".bin"
    name = f"{uuid.uuid4().hex}{ext}"
    path = UPLOAD_DIR / name
    try:
        with path.open("wb") as f:
            shutil.copyfileobj(file.file, f)
    except OSError as e:
        raise HTTPException(status_code=500, detail=f"Save failed: {e}") from e
    try:
        from app.agents import run_ocr_and_extract_with_trace, save_invoice_from_extraction

        raw_text, extracted_json, steps_log = run_ocr_and_extract_with_trace(str(path))
        inv = save_invoice_from_extraction(db, raw_text, extracted_json, file_path=str(path))
        return InvoiceOut(
            id=inv.id,
            date=inv.date.isoformat() if inv.date else None,
            amount=inv.amount,
            vendor=inv.vendor,
            raw_text=(inv.raw_text[:200] + "...") if inv.raw_text and len(inv.raw_text) > 200 else inv.raw_text,
            extracted_json=inv.extracted_json,
            file_path=inv.file_path,
            created_at=inv.created_at.isoformat(),
            workflow_steps=steps_log,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Extraction failed: {e}") from e


@router.get("/invoices", response_model=list[InvoiceOut])
def list_invoices(db: Session = Depends(get_db)) -> list[InvoiceOut]:
    """List all invoices."""
    rows = db.query(Invoice).order_by(Invoice.created_at.desc()).all()
    return [
        InvoiceOut(
            id=r.id,
            date=r.date.isoformat() if r.date else None,
            amount=r.amount,
            vendor=r.vendor,
            raw_text=(r.raw_text[:200] + "...") if r.raw_text and len(r.raw_text) > 200 else r.raw_text,
            extracted_json=r.extracted_json,
            file_path=r.file_path,
            created_at=r.created_at.isoformat(),
        )
        for r in rows
    ]


@router.post("/match", response_model=MatchResult)
def run_match(
    body: MatchRequest,
    db: Session = Depends(get_db),
) -> MatchResult:
    """Run three-way matching (delegated to MatchingAgent in agents.py)."""
    from app.agents import run_matching_agent

    return run_matching_agent(
        invoice_id=body.invoice_id,
        po_id=body.po_id,
        receipt_id=body.receipt_id,
        db=db,
    )


@router.post("/tax-assist", response_model=TaxReportOut)
def tax_assist(
    body: TaxAssistRequest,
    db: Session = Depends(get_db),
) -> TaxReportOut:
    """Generate tax report for an invoice (delegated to TaxAgent)."""
    from app.agents import run_tax_agent

    try:
        return run_tax_agent(invoice_id=body.invoice_id, db=db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@router.get("/analytics", response_model=AnalyticsSummaryOut)
def get_analytics(db: Session = Depends(get_db)) -> AnalyticsSummaryOut:
    """Return aggregated spend, counts, and top vendors for the dashboard."""
    invoices = db.query(Invoice).all()
    amounts = [float(inv.amount) for inv in invoices if inv.amount is not None]
    total_spend = round(sum(amounts), 2)
    avg_amount = round(total_spend / len(amounts), 2) if amounts else 0.0

    vendor_totals: dict[str, list[float]] = defaultdict(list)
    for inv in invoices:
        vendor_name = (inv.vendor or "Unknown Vendor").strip() or "Unknown Vendor"
        vendor_totals[vendor_name].append(float(inv.amount or 0.0))

    top_vendors = [
        VendorSpendOut(
            vendor=vendor,
            total_spend=round(sum(vals), 2),
            invoice_count=len(vals),
        )
        for vendor, vals in sorted(
            vendor_totals.items(), key=lambda kv: sum(kv[1]), reverse=True
        )[:5]
    ]

    return AnalyticsSummaryOut(
        total_invoices=len(invoices),
        total_spend=total_spend,
        avg_invoice_amount=avg_amount,
        total_vouchers=db.query(Voucher).count(),
        total_pos=db.query(PO).count(),
        total_receipts=db.query(Receipt).count(),
        top_vendors=top_vendors,
    )


@router.get("/invoices/export")
def export_invoices_csv(db: Session = Depends(get_db)) -> StreamingResponse:
    """Export all invoices as a downloadable CSV file."""
    rows = db.query(Invoice).order_by(Invoice.created_at.desc()).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Date", "Vendor", "Amount", "Created At"])
    for r in rows:
        writer.writerow([
            r.id,
            r.date.isoformat() if r.date else "",
            r.vendor or "",
            f"{r.amount:.2f}" if r.amount is not None else "",
            r.created_at.isoformat(),
        ])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="invoices_export.csv"'},
    )


@router.delete("/invoices/{invoice_id}")
def delete_invoice(invoice_id: int, db: Session = Depends(get_db)) -> dict:
    """Delete an invoice and its associated vouchers and tax reports."""
    inv = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    db.query(Voucher).filter(Voucher.invoice_id == invoice_id).delete()
    db.query(TaxReport).filter(TaxReport.invoice_id == invoice_id).delete()
    db.delete(inv)
    db.commit()
    return {"deleted": True, "id": invoice_id}


@router.post("/pos", response_model=POOut)
def create_po(body: POCreate, db: Session = Depends(get_db)) -> POOut:
    """Create a Purchase Order for three-way matching."""
    po = PO(details=body.model_dump())
    db.add(po)
    db.commit()
    db.refresh(po)
    return POOut(id=po.id, details=po.details, created_at=po.created_at.isoformat())


@router.get("/pos", response_model=list[POOut])
def list_pos(db: Session = Depends(get_db)) -> list[POOut]:
    """List all Purchase Orders."""
    rows = db.query(PO).order_by(PO.created_at.desc()).all()
    return [POOut(id=r.id, details=r.details, created_at=r.created_at.isoformat()) for r in rows]


@router.post("/receipts", response_model=ReceiptOut)
def create_receipt(body: ReceiptCreate, db: Session = Depends(get_db)) -> ReceiptOut:
    """Create a Goods Receipt for three-way matching."""
    receipt = Receipt(details=body.model_dump())
    db.add(receipt)
    db.commit()
    db.refresh(receipt)
    return ReceiptOut(
        id=receipt.id, details=receipt.details, created_at=receipt.created_at.isoformat()
    )


@router.get("/receipts", response_model=list[ReceiptOut])
def list_receipts(db: Session = Depends(get_db)) -> list[ReceiptOut]:
    """List all Goods Receipts."""
    rows = db.query(Receipt).order_by(Receipt.created_at.desc()).all()
    return [
        ReceiptOut(id=r.id, details=r.details, created_at=r.created_at.isoformat())
        for r in rows
    ]
