"""Pydantic schemas for API request/response."""

from typing import Any

from pydantic import BaseModel, Field


class InvoiceOut(BaseModel):
    """Invoice list/detail response."""

    id: int
    date: str | None = None
    amount: float | None = None
    vendor: str | None = None
    raw_text: str | None = None
    extracted_json: dict[str, Any] | None = None
    file_path: str | None = None
    created_at: str
    workflow_steps: list[str] | None = None  # LangGraph ingest pipeline steps (upload only)


class MatchRequest(BaseModel):
    """Request body for three-way match."""

    invoice_id: int
    po_id: int | None = None
    receipt_id: int | None = None


class MatchResult(BaseModel):
    """Result of matching agent."""

    matched: bool
    message: str
    details: dict[str, Any] | None = None


class TaxAssistRequest(BaseModel):
    """Request body for tax-assist."""

    invoice_id: int


class TaxReportOut(BaseModel):
    """Tax report response."""

    id: int
    invoice_id: int
    summary: str | None = None
    vat_amount: float | None = None
    deductions: dict[str, Any] | None = None
    created_at: str


class VendorSpendOut(BaseModel):
    """Aggregated spend per vendor."""

    vendor: str
    total_spend: float
    invoice_count: int


class AnalyticsSummaryOut(BaseModel):
    """Ledger analytics summary for the dashboard."""

    total_invoices: int
    total_spend: float
    avg_invoice_amount: float
    total_vouchers: int
    total_pos: int
    total_receipts: int
    top_vendors: list[VendorSpendOut]


class POCreate(BaseModel):
    """Create a Purchase Order record."""

    vendor: str = Field(..., min_length=1)
    amount: float = Field(..., ge=0)
    po_number: str | None = None
    items: list[dict[str, Any]] = Field(default_factory=list)


class POOut(BaseModel):
    """Purchase Order response."""

    id: int
    details: dict[str, Any] | None = None
    created_at: str


class ReceiptCreate(BaseModel):
    """Create a Goods Receipt record."""

    vendor: str = Field(..., min_length=1)
    amount: float = Field(..., ge=0)
    po_id: int | None = None
    items: list[dict[str, Any]] = Field(default_factory=list)


class ReceiptOut(BaseModel):
    """Goods Receipt response."""

    id: int
    details: dict[str, Any] | None = None
    created_at: str
