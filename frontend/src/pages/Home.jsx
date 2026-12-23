import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getAnalytics } from '../api'
import UploadForm from '../components/UploadForm'

export default function Home() {
  const [analytics, setAnalytics] = useState(null)

  useEffect(() => {
    getAnalytics()
      .then(setAnalytics)
      .catch(() => setAnalytics(null))
  }, [])

  const stats = [
    {
      label: 'Total Invoices',
      value: analytics ? analytics.total_invoices : '—',
    },
    {
      label: 'Total Spend',
      value: analytics ? `$${analytics.total_spend.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : '—',
    },
    {
      label: 'Avg Invoice',
      value: analytics ? `$${analytics.avg_invoice_amount.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : '—',
    },
    {
      label: 'Vouchers / POs',
      value: analytics ? `${analytics.total_vouchers} / ${analytics.total_pos}` : '—',
    },
  ]

  const maxVendorSpend = analytics?.top_vendors?.length
    ? Math.max(...analytics.top_vendors.map((v) => v.total_spend), 1)
    : 1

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

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((s) => (
          <div
            key={s.label}
            className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm"
          >
            <p className="text-xs font-medium uppercase tracking-wide text-gray-400">
              {s.label}
            </p>
            <p className="mt-1 text-2xl font-semibold tabular-nums text-gray-900">
              {s.value}
            </p>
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

      {analytics?.top_vendors?.length > 0 && (
        <section className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm ring-1 ring-gray-100">
          <h2 className="text-base font-semibold text-gray-900">Top Vendors by Spend</h2>
          <div className="mt-4 space-y-3">
            {analytics.top_vendors.map((v) => {
              const pct = Math.max(8, Math.round((v.total_spend / maxVendorSpend) * 100))
              return (
                <div key={v.vendor} className="space-y-1">
                  <div className="flex items-center justify-between text-sm">
                    <span className="font-medium text-gray-700">{v.vendor}</span>
                    <span className="tabular-nums text-gray-500">
                      ${v.total_spend.toFixed(2)} ({v.invoice_count})
                    </span>
                  </div>
                  <div className="h-2 w-full overflow-hidden rounded-full bg-gray-100">
                    <div
                      className="h-full rounded-full bg-violet-600"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              )
            })}
          </div>
        </section>
      )}

      <p className="text-sm text-gray-500">
        Need test data? Try <code className="rounded bg-gray-100 px-1.5 py-0.5 text-xs">samples/sample_invoice.png</code>, then visit{' '}
        <Link to="/invoices" className="font-medium text-violet-700 hover:underline">
          Invoices
        </Link>{' '}
        for matching, CSV export, and tax assistance.
      </p>
    </div>
  )
}
