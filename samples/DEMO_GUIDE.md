# FinPilot AI — Demo Guide

Use the included sample invoice ([`sample_invoice.png`](./sample_invoice.png)) to test the full end-to-end pipeline.

## 1. Upload & Extract
1. Open the **Dashboard** at `http://localhost:3001`.
2. Drag and drop `samples/sample_invoice.png` into the upload area (or click to browse) and click **Upload**.
3. The backend runs the LangGraph ingest pipeline (`OCR -> LLM extraction -> validation`) using `llama3` via Ollama and saves the structured invoice & accounting voucher to SQLite.

## 2. Review & Three-Way Match
1. Navigate to **Invoices** (`http://localhost:3001/invoices`).
2. Verify the extracted vendor (`ACME CLOUD SERVICES INC.`), date (`2026-12-15`), line items, and total (`$1,210.00`).
3. Click **Match** on any invoice to run three-way matching against purchase orders and receipts.

## 3. Tax & VAT Summary
1. Navigate to **Reports** (`http://localhost:3001/reports`).
2. Generate a VAT/GST & tax filing summary from your stored invoices.

## 4. Explore the API
- Open `http://localhost:8000/docs` for the interactive FastAPI Swagger UI.
