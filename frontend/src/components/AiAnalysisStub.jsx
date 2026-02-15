import React, { useState, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import { getAiStatus, aiAnalyze } from '../api'

export default function AiAnalysisStub({ tableContext, analysisData, onAnswer, onProvider }) {
  const [query, setQuery] = useState('')
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(null)
  const [error, setError] = useState('')
  const [status, setStatus] = useState({ gigachat: false, yandexgpt: false })

  useEffect(() => {
    getAiStatus()
      .then(setStatus)
      .catch(() => setStatus({ gigachat: false, yandexgpt: false }))
  }, [])

  const [answerProvider, setAnswerProvider] = useState(null)

  const buildPayload = () => ({
    query: query.trim(),
    table_columns: tableContext?.columns ?? [],
    table_rows: tableContext?.rows ?? [],
    total_rows: tableContext?.total_rows ?? 0,
    analysis: analysisData ?? null,
  })

  const handleSubmit = async (e, provider) => {
    e.preventDefault()
    if (!provider) return
    setError('')
    setAnswer('')
    setAnswerProvider(null)
    setLoading(provider)
    try {
      const res = await aiAnalyze({ ...buildPayload(), provider })
      const providerName = res.provider || null
      const answerText = res.answer || res.error || 'Нет ответа'
      setAnswerProvider(providerName)
      setAnswer(answerText)
      onAnswer?.(answerText)
      onProvider?.(providerName)
    } catch (err) {
      setError(err.message || 'Ошибка запроса')
    } finally {
      setLoading(null)
    }
  }

  return (
    <div className="w-100">
      <div className="d-flex align-items-center gap-2 mb-2 flex-wrap">
        <span className="small text-muted">Нейросети:</span>
        <span
          className={`badge ${status.gigachat ? 'bg-success' : 'bg-secondary'}`}
          title={status.gigachat ? 'GigaChat подключён' : 'GigaChat не подключён'}
        >
          GigaChat {status.gigachat ? 'подключён' : '—'}
        </span>
        <span
          className={`badge ${status.yandexgpt ? 'bg-success' : 'bg-secondary'}`}
          title={status.yandexgpt ? 'YandexGPT подключён' : 'YandexGPT не подключён'}
        >
          YandexGPT {status.yandexgpt ? 'подключён' : '—'}
        </span>
      </div>
      <form className="d-flex gap-2 flex-wrap align-items-start">
        <input
          type="text"
          className="form-control"
          placeholder="Вопрос по данным (в LLM передаётся видимая страница таблицы и предварительный анализ)"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          style={{ minWidth: 280 }}
          onKeyDown={(e) => {
            if (e.key === 'Enter') e.preventDefault()
          }}
        />
        <button
          type="button"
          className="btn btn-outline-secondary"
          disabled={loading !== null}
          onClick={(e) => handleSubmit(e, 'gigachat')}
          title={status.gigachat ? 'Отправить запрос в GigaChat' : 'GigaChat может быть недоступен — проверьте .env'}
        >
          {loading === 'gigachat' ? 'Отправка…' : 'Анализ GigaChat'}
        </button>
        <button
          type="button"
          className="btn btn-outline-secondary"
          disabled={loading !== null}
          onClick={(e) => handleSubmit(e, 'yandexgpt')}
          title={status.yandexgpt ? 'Отправить запрос в YandexGPT' : 'YandexGPT может быть недоступен — проверьте .env'}
        >
          {loading === 'yandexgpt' ? 'Отправка…' : 'Анализ YandexGPT'}
        </button>
      </form>
      {error && <p className="text-danger small mt-2 mb-0">{error}</p>}
      {answer && (
        <div className="mt-3 p-3 bg-light rounded border ai-answer">
          <div className="small mb-2">
            <span className="text-muted">Ответ от </span>
            <strong>{answerProvider || 'нейросети'}</strong>
          </div>
          <div className="ai-answer-body">
            <ReactMarkdown>{answer}</ReactMarkdown>
          </div>
        </div>
      )}
    </div>
  )
}
