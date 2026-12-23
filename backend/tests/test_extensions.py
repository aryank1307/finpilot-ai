"""Tests for FinPilot AI extended endpoints (analytics, export, delete, POs, receipts)."""

from fastapi.testclient import TestClient


def test_analytics_empty(client: TestClient):
    r = client.get("/api/analytics")
    assert r.status_code == 200
    data = r.json()
    assert data["total_invoices"] == 0
    assert data["total_spend"] == 0.0
    assert data["top_vendors"] == []


def test_export_invoices_csv(client: TestClient):
    r = client.get("/api/invoices/export")
    assert r.status_code == 200
    assert "text/csv" in r.headers.get("content-type", "")
    assert r.text.startswith("ID,Date,Vendor,Amount,Created At")


def test_delete_invoice_not_found(client: TestClient):
    r = client.delete("/api/invoices/99999")
    assert r.status_code == 404


def test_create_and_list_po_and_receipt(client: TestClient):
    po_res = client.post(
        "/api/pos",
        json={"vendor": "Acme Cloud", "amount": 1210.0, "po_number": "PO-101"},
    )
    assert po_res.status_code == 200
    po_id = po_res.json()["id"]

    rec_res = client.post(
        "/api/receipts",
        json={"vendor": "Acme Cloud", "amount": 1210.0, "po_id": po_id},
    )
    assert rec_res.status_code == 200

    assert len(client.get("/api/pos").json()) == 1
    assert len(client.get("/api/receipts").json()) == 1
