import React, { useState, useEffect } from 'react'
import { getTable } from '../api'

export default function DataTable({ onTableDataLoad }) {
  const [data, setData] = useState({ columns: [], rows: [], total_rows: 0, page: 1, per_page: 25 })
  const [page, setPage] = useState(1)
  const [perPage, setPerPage] = useState(25)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    setError('')
    getTable(page, perPage)
      .then((res) => {
        if (!cancelled) {
          setData(res)
          onTableDataLoad?.(res)
        }
      })
      .catch((err) => {
        if (!cancelled) setError(err.message)
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => { cancelled = true }
  }, [page, perPage, onTableDataLoad])

  const totalPages = Math.ceil((data.total_rows || 0) / perPage) || 1

  return (
    <section className="card shadow-sm mb-4">
      <div className="card-body">
        <h2 className="h5 card-title">Таблица</h2>
        {error && <p className="text-danger small">{error}</p>}
        {loading ? (
          <p className="text-muted">Загрузка…</p>
        ) : (
          <>
            <div className="table-responsive">
              <table className="table table-striped table-hover table-sm">
                <thead>
                  <tr>
                    {data.columns?.map((col) => (
                      <th key={col}>{col}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.rows?.map((row, i) => (
                    <tr key={i}>
                      {data.columns?.map((col, j) => (
                        <td key={j}>{row[j] != null ? String(row[j]) : '—'}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="d-flex justify-content-between align-items-center flex-wrap gap-2 mt-2">
              <div className="d-flex align-items-center gap-2">
                <label className="small text-muted mb-0">Строк на странице:</label>
                <select
                  className="form-select form-select-sm w-auto"
                  value={perPage}
                  onChange={(e) => { setPerPage(Number(e.target.value)); setPage(1) }}
                >
                  <option value={10}>10</option>
                  <option value={25}>25</option>
                  <option value={50}>50</option>
                </select>
              </div>
              <div className="d-flex align-items-center gap-2">
                <button
                  type="button"
                  className="btn btn-outline-secondary btn-sm"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => p - 1)}
                >
                  Предыдущая
                </button>
                <span className="small text-muted">
                  Стр. {page} из {totalPages} (всего {data.total_rows ?? 0})
                </span>
                <button
                  type="button"
                  className="btn btn-outline-secondary btn-sm"
                  disabled={page >= totalPages}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Следующая
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </section>
  )
}
