import { Link } from 'react-router-dom'
import UploadForm from '../components/UploadForm'

const highlights = [
  {
    title: 'OCR + LLM Extraction',
    desc: 'Extracts vendor, invoice date, line items, and totals from PDFs or images via LangGraph.',
  },
  {
    title: '3-Way PO Matching',
    desc: 'Cross-checks invoices against purchase orders and receipts to flag discrepancies.',
  },
  {
    title: 'Tax & VAT Insights',
    desc: 'Generates tax summaries, deduction flags, and filing-ready reports automatically.',
  },
]

export default function Home() {
  return (
    <div className="space-y-8">
      <div>
        <span className="inline-flex items-center rounded-full bg-violet-50 px-2.5 py-0.5 text-xs font-medium text-violet-700 ring-1 ring-violet-200">
          Local AI Finance Workspace
        </span>
        <h1 className="mt-2 text-2xl font-semibold tracking-tight text-gray-900 sm:text-3xl">
          Invoice &amp; Tax Dashboard
        </h1>
        <p className="mt-2 max-w-2xl text-gray-500">
          Upload an invoice (PDF or image). A LangGraph pipeline runs ingest &rarr; OCR &rarr;
          extract &rarr; validate before saving to your ledger.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        {highlights.map((item) => (
          <div
            key={item.title}
            className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm"
          >
            <h3 className="text-sm font-semibold text-gray-900">{item.title}</h3>
            <p className="mt-1 text-xs leading-relaxed text-gray-500">{item.desc}</p>
          </div>
        ))}
      </div>

      <section className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm ring-1 ring-gray-100 sm:p-8">
        <h2 className="text-base font-semibold text-gray-900">Upload invoice</h2>
        <p className="mt-1 text-sm text-gray-500">
          Extraction uses your local Ollama (<code className="text-xs text-violet-700">llama3</code>) or OpenAI if configured.
        </p>
        <div className="mt-6">
          <UploadForm />
        </div>
      </section>

      <p className="text-sm text-gray-500">
        Need test data? Try <code className="rounded bg-gray-100 px-1.5 py-0.5 text-xs">samples/sample_invoice.png</code>, then visit{' '}
        <Link to="/invoices" className="font-medium text-violet-700 hover:underline">
          Invoices
        </Link>{' '}
        for matching and tax assistance.
      </p>
    </div>
  )
}
