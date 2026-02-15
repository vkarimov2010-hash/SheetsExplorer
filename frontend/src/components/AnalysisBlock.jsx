import React, { useState, useEffect } from 'react'
import { getAnalysis } from '../api'

function formatVal(v) {
  if (v == null || v === '') return '—'
  if (typeof v === 'number' && Number.isFinite(v)) return Number.isInteger(v) ? v : v.toFixed(2)
  return String(v)
}

export default function AnalysisBlock({ onAnalysisLoad }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let cancelled = false
    getAnalysis()
      .then((res) => {
        if (!cancelled) {
          setData(res)
          onAnalysisLoad?.(res)
        }
      })
      .catch((err) => { if (!cancelled) setError(err.message) })
      .finally(() => { if (!cancelled) setLoading(false) })
    return () => { cancelled = true }
  }, [onAnalysisLoad])

  if (loading) return <section className="card shadow-sm mb-4"><div className="card-body"><p className="text-muted mb-0">Загрузка анализа…</p></div></section>
  if (error) return <section className="card shadow-sm mb-4"><div className="card-body"><p className="text-danger mb-0">{error}</p></div></section>
  if (!data || data.error) return null

  return (
    <section className="card shadow-sm mb-4">
      <div className="card-body">
        <h2 className="h5 card-title">Анализ данных</h2>

        {data.dtypes && Object.keys(data.dtypes).length > 0 && (
          <div className="mb-4">
            <h3 className="h6 text-muted">Типы колонок и пропуски</h3>
            <div className="table-responsive">
              <table className="table table-sm table-bordered">
                <thead><tr><th>Колонка</th><th>Тип</th><th>Заполнено</th><th>Пропусков</th></tr></thead>
                <tbody>
                  {Object.entries(data.dtypes).map(([col, info]) => (
                    <tr key={col}>
                      <td>{col}</td>
                      <td><code className="small">{info.dtype}</code></td>
                      <td>{info.count}</td>
                      <td>{info.missing}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {data.describe && Object.keys(data.describe).length > 0 && (
          <div className="mb-4">
            <h3 className="h6 text-muted">Статистика по числовым колонкам</h3>
            <div className="table-responsive">
              <table className="table table-sm table-bordered">
                <thead>
                  <tr>
                    <th>Колонка</th>
                    <th>count</th>
                    <th>mean</th>
                    <th>std</th>
                    <th>min</th>
                    <th>25%</th>
                    <th>50%</th>
                    <th>75%</th>
                    <th>max</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(data.describe).map(([col, stats]) => (
                    <tr key={col}>
                      <td>{col}</td>
                      <td>{formatVal(stats.count)}</td>
                      <td>{formatVal(stats.mean)}</td>
                      <td>{formatVal(stats.std)}</td>
                      <td>{formatVal(stats.min)}</td>
                      <td>{formatVal(stats['25%'])}</td>
                      <td>{formatVal(stats['50%'])}</td>
                      <td>{formatVal(stats['75%'])}</td>
                      <td>{formatVal(stats.max)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {data.pivot && data.pivot.rows && data.pivot.rows.length > 0 && (
          <div>
            <h3 className="h6 text-muted">Сводка: {data.pivot.group_column} → {data.pivot.agg_column}</h3>
            <div className="table-responsive">
              <table className="table table-sm table-bordered">
                <thead>
                  <tr>
                    {data.pivot.columns.map((c) => <th key={c}>{c}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {data.pivot.rows.map((row, i) => (
                    <tr key={i}>
                      {row.map((cell, j) => <td key={j}>{formatVal(cell)}</td>)}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </section>
  )
}
