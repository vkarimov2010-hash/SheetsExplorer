import React, { useState, useEffect } from 'react'
import { getCharts } from '../api'

export default function ChartsGallery() {
  const [charts, setCharts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [zoomUrl, setZoomUrl] = useState(null)

  useEffect(() => {
    let cancelled = false
    getCharts()
      .then((res) => { if (!cancelled) setCharts(Array.isArray(res) ? res : res.charts || []) })
      .catch((err) => { if (!cancelled) setError(err.message) })
      .finally(() => { if (!cancelled) setLoading(false) })
    return () => { cancelled = true }
  }, [])

  if (loading) return <section className="card shadow-sm mb-4"><div className="card-body"><p className="text-muted mb-0">Загрузка диаграмм…</p></div></section>
  if (error) return <section className="card shadow-sm mb-4"><div className="card-body"><p className="text-danger mb-0">{error}</p></div></section>

  return (
    <section className="card shadow-sm mb-4">
      <div className="card-body">
        <h2 className="h5 card-title">Диаграммы</h2>
        <div className="row g-3">
          {charts.map((item, i) => (
            <div key={i} className="col-12 col-md-6 col-lg-4 chart-wrap">
              {item.image_base64 ? (
                <img
                  src={`data:image/png;base64,${item.image_base64}`}
                  alt={item.title || `Диаграмма ${i + 1}`}
                  className="img-fluid rounded cursor-pointer"
                  style={{ cursor: 'pointer' }}
                  onClick={() => setZoomUrl(`data:image/png;base64,${item.image_base64}`)}
                />
              ) : (
                <div className="bg-light rounded p-3 text-muted small">{item.title || 'Нет данных'}</div>
              )}
            </div>
          ))}
        </div>
        {zoomUrl && (
          <div className="modal show d-block" style={{ backgroundColor: 'rgba(0,0,0,0.5)' }} onClick={() => setZoomUrl(null)}>
            <div className="modal-dialog modal-xl modal-dialog-centered" onClick={(e) => e.stopPropagation()}>
              <div className="modal-content">
                <div className="modal-body p-0 text-center">
                  <img src={zoomUrl} alt="Увеличенная диаграмма" className="img-fluid" />
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </section>
  )
}
