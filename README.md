# FinPilot AI — Invoice & Tax Assistant

**Automate invoice OCR extraction, voucher entry, three-way PO matching, and tax filing summaries with local LLMs (Ollama) or OpenAI.**

Built by **Aryan Khatri** (`@aryank1307`) as an extended fork of [`GioDio1002/invoice-ai-agent`](https://github.com/GioDio1002/invoice-ai-agent) (MIT License), using **FastAPI**, **LangGraph**, **React + Vite + Tailwind CSS**, and **Ollama (`llama3`)**.

---

## Key Extensions & Contributions

On top of the base OCR + LangGraph invoice pipeline, this fork adds:
- **Ledger Analytics API & Dashboard KPIs** (`GET /api/analytics`): Live total invoices, total spend, average invoice amount, voucher/PO counts, and a top-vendors spend breakdown chart.
- **Invoice Management & CSV Export**: Search/filter by vendor, ID, or date; delete invoices with cascading voucher/tax-report cleanup (`DELETE /api/invoices/{id}`); and one-click CSV export (`GET /api/invoices/export`).
- **Purchase Order & Receipt APIs** (`POST/GET /api/pos`, `POST/GET /api/receipts`): Full CRUD support for POs and goods receipts so three-way matching works end-to-end.
- **Modern LangChain-Ollama Integration & Tests**: Migrated `ChatOllama` to `langchain-ollama`, added `tests/test_extensions.py` (`10/10` pytest passing), and included a ready-to-run sample invoice & demo guide.

## Core Features

- **Invoice Recognition (LangGraph Pipeline)**: Upload PDFs or images; runs `ingest -> OCR -> LLM extraction -> validation` to extract vendor, date, line items, and totals.
- **Automatic Voucher Entry**: Generates structured accounting vouchers from extracted invoice data and persists them in SQLite.
- **Three-Way Matching**: Cross-checks invoices against purchase orders and receipts to flag quantity or price discrepancies.
- **Tax & VAT Assistance**: Produces VAT/GST summaries, deduction flags, and filing-ready reports.
- **Privacy-First Local AI**: Runs 100% locally via Docker Compose + Ollama (`llama3`), with optional OpenAI support (`OPENAI_API_KEY`).

---

## Screenshots

### Dashboard & Invoice Upload
![FinPilot AI Dashboard](docs/screenshots/dashboard.png)

### Invoices & Three-Way Matching
![FinPilot AI Invoices](docs/screenshots/invoices.png)

### Tax & VAT Reports
![FinPilot AI Reports](docs/screenshots/reports.png)

### Interactive API Docs (FastAPI Swagger UI)
![FinPilot AI API Docs](docs/screenshots/api-docs.png)

---

## Architecture

```mermaid
flowchart LR
    U[React + Vite UI] -->|REST /api| B[FastAPI Backend]
    B --> LG[LangGraph Pipeline: Ingest -> OCR -> Extract -> Validate]
    LG -->|Tesseract / PyPDF2| OCR[Text Extraction]
    LG -->|llama3 / OpenAI| LLM[Structured JSON Parser]
    B --> DB[(SQLite + FAISS RAG)]
    LLM --> O[Ollama Container]
```

---

## Tech Stack

- **Frontend**: React 18, Vite 5, Tailwind CSS v4, React Router
- **Backend**: Python 3.11, FastAPI, SQLAlchemy (SQLite), Tesseract OCR, PyPDF2
- **AI / Orchestration**: LangGraph, LangChain, Ollama (`llama3`) / OpenAI, FAISS

---

## Quick Start

### Option 1: Docker Compose (Recommended)

1. Copy the environment template:
   ```bash
   cp env.example .env
   ```
2. Build and start all services (`frontend`, `backend`, `ollama`):
   ```bash
   docker compose up -d --build
   ```
3. Pull the local LLM model (one-time):
   ```bash
   docker exec invoice-ai-agent-ollama-1 ollama pull llama3
   ```
4. Open the app:
   - **Frontend**: http://localhost:3001
   - **Backend API Docs**: http://localhost:8000/docs

### Option 2: Local Development (Without Docker)

#### 1. Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

#### 3. Ollama
```bash
ollama pull llama3
```
Open **http://localhost:5173** (Vite) and **http://localhost:8000/docs** (API).

---

## Try the Demo

A ready-to-use sample invoice and walkthrough are included in [`samples/`](samples/):

1. Open **http://localhost:3001**.
2. Upload [`samples/sample_invoice.png`](samples/sample_invoice.png).
3. Inspect the extracted record in **Invoices**, run **Match**, and generate a summary in **Reports**.

See [`samples/DEMO_GUIDE.md`](samples/DEMO_GUIDE.md) for the full step-by-step guide.

---

## Testing

- **Backend**: `cd backend && pytest`
- **Frontend**: `cd frontend && npm test`

---

## License

MIT — see [LICENSE](LICENSE).
