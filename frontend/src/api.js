const API_BASE = import.meta.env.VITE_API_BASE || ''

export async function resetData() {
  const res = await fetch(`${API_BASE}/api/reset`, { method: 'POST' })
  if (!res.ok) throw new Error('Ошибка сброса')
  return res.json()
}

export async function uploadFile(formData) {
  const res = await fetch(`${API_BASE}/api/upload`, {
    method: 'POST',
    body: formData,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.error || res.statusText)
  }
  return res.json()
}

export async function getTable(page = 1, perPage = 25) {
  const params = new URLSearchParams({ page: String(page), per_page: String(perPage) })
  const res = await fetch(`${API_BASE}/api/table?${params}`)
  if (!res.ok) throw new Error('Ошибка загрузки таблицы')
  return res.json()
}

export async function getAnalysis() {
  const res = await fetch(`${API_BASE}/api/analysis`)
  if (!res.ok) throw new Error('Ошибка загрузки анализа')
  return res.json()
}

export async function getCharts() {
  const res = await fetch(`${API_BASE}/api/charts`)
  if (!res.ok) throw new Error('Ошибка загрузки диаграмм')
  return res.json()
}

export async function exportPdf(options = {}) {
  const res = await fetch(`${API_BASE}/api/export/pdf`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      include_table: options.include_table !== false,
      include_analysis: options.include_analysis !== false,
      include_charts: options.include_charts !== false,
      table_rows: options.table_rows ?? 100,
      ai_answer: options.ai_answer ?? '',
      ai_provider: options.ai_provider ?? '',
    }),
  })
  if (!res.ok) throw new Error('Ошибка экспорта PDF')
  const blob = await res.blob()
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = res.headers.get('Content-Disposition')?.match(/filename="?([^";]+)"?/)?.[1] || 'export.pdf'
  a.click()
  URL.revokeObjectURL(url)
}

export async function getAiStatus() {
  const res = await fetch(`${API_BASE}/api/ai/status`)
  if (!res.ok) return { gigachat: false, yandexgpt: false }
  return res.json()
}

export async function aiAnalyze(payload) {
  const res = await fetch(`${API_BASE}/api/ai/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!res.ok) throw new Error('Ошибка запроса к нейросети')
  return res.json()
}
