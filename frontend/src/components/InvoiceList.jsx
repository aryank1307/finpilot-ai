import { useEffect, useState } from 'react'
import { deleteInvoice, getExportCsvUrl, getInvoices } from '../api'
import MatchButton from './MatchButton'
import TaxReportView from './TaxReportView'

export default function InvoiceList() {
  const [invoices, setInvoices] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')

  const refresh = async () => {
    setLoading(true)
    try {
      const data = await getInvoices()
      setInvoices(data)
    } catch {
      setInvoices([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    refresh()
  }, [])

  const handleDelete = async (id) => {
    try {
      await deleteInvoice(id)
      setInvoices((prev) => prev.filter((inv) => inv.id !== id))
    } catch {
      // ignore transient errors
    }
  }

  const filtered = invoices.filter((inv) => {
    const q = search.trim().toLowerCase()
    if (!q) return true
    return (
      (inv.vendor || '').toLowerCase().includes(q) ||
      String(inv.id).includes(q) ||
      (inv.date || '').includes(q)
    )
  })

  if (loading) {
    return <p className="text-sm text-gray-500">Loading invoices…</p>
  }
  if (!invoices.length) {
    return (
      <div className="rounded-2xl border border-dashed border-gray-300 bg-white p-12 text-center">
        <p className="text-gray-500">No invoices yet.</p>
        <p className="mt-1 text-sm text-gray-400">Upload from Dashboard.</p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <input
          type="search"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search by vendor, ID, or date..."
          className="w-full max-w-xs rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 placeholder-gray-400 focus:border-violet-500 focus:outline-none focus:ring-1 focus:ring-violet-500"
        />
        <a
          href={getExportCsvUrl()}
          download="invoices_export.csv"
          className="inline-flex items-center rounded-lg border border-gray-300 bg-white px-3.5 py-2 text-sm font-medium text-gray-700 shadow-sm hover:bg-gray-50"
        >
          Export CSV
        </a>
      </div>

      <div className="overflow-hidden rounded-2xl border border-gray-200 bg-white shadow-sm ring-1 ring-gray-100">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200 text-left text-sm">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 font-semibold text-gray-700">ID</th>
                <th className="px-4 py-3 font-semibold text-gray-700">Date</th>
                <th className="px-4 py-3 font-semibold text-gray-700">Vendor</th>
                <th className="px-4 py-3 font-semibold text-gray-700">Amount</th>
                <th className="px-4 py-3 font-semibold text-gray-700">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {filtered.map((inv) => (
                <tr key={inv.id} className="hover:bg-gray-50/60">
                  <td className="whitespace-nowrap px-4 py-3 font-mono text-gray-600">
                    {inv.id}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 text-gray-700">
                    {inv.date ?? '—'}
                  </td>
                  <td className="max-w-[200px] truncate px-4 py-3 text-gray-900">
                    {inv.vendor ?? '—'}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 tabular-nums text-gray-700">
                    {inv.amount != null ? `$${Number(inv.amount).toFixed(2)}` : '—'}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3">
                    <div className="flex flex-wrap items-center gap-2">
                      <MatchButton invoiceId={inv.id} />
                      <TaxReportView invoiceId={inv.id} />
                      <button
                        type="button"
                        onClick={() => handleDelete(inv.id)}
                        className="rounded-lg border border-red-200 px-2.5 py-1 text-xs font-medium text-red-600 hover:bg-red-50"
                      >
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
