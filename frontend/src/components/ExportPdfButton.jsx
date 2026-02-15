import React, { useState } from 'react'
import { exportPdf } from '../api'

export default function ExportPdfButton({ aiAnswer, aiProvider }) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleClick = async () => {
    setError('')
    setLoading(true)
    try {
      await exportPdf({
        include_table: true,
        include_analysis: true,
        include_charts: true,
        table_rows: 100,
        ai_answer: aiAnswer ?? '',
        ai_provider: aiProvider ?? '',
      })
    } catch (err) {
      setError(err.message || 'Ошибка экспорта')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <button type="button" className="btn btn-outline-primary" onClick={handleClick} disabled={loading}>
        {loading ? 'Экспорт…' : 'Сохранить в PDF'}
      </button>
      {error && <span className="text-danger small ms-2">{error}</span>}
    </div>
  )
}
