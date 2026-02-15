import React, { useState } from 'react'
import { uploadFile } from '../api'

export default function FileUpload({ onSuccess }) {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!file) return
    setError('')
    setLoading(true)
    try {
      const formData = new FormData()
      formData.append('file', file)
      await uploadFile(formData)
      onSuccess?.()
    } catch (err) {
      setError(err.message || 'Ошибка загрузки')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card shadow-sm mb-4">
      <div className="card-body">
        <h2 className="h5 card-title">Загрузка файла</h2>
        <form onSubmit={handleSubmit} className="d-flex flex-wrap gap-2 align-items-end">
          <div className="flex-grow-1">
            <input
              type="file"
              className="form-control"
              accept=".xlsx,.csv,.pdf"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
            />
          </div>
          <button type="submit" className="btn btn-primary" disabled={!file || loading}>
            {loading ? 'Загрузка…' : 'Загрузить'}
          </button>
        </form>
        {error && <p className="text-danger small mt-2 mb-0">{error}</p>}
      </div>
    </section>
  )
}
