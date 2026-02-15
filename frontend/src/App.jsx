import React, { useState } from 'react'
import FileUpload from './components/FileUpload'
import DataTable from './components/DataTable'
import AnalysisBlock from './components/AnalysisBlock'
import ChartsGallery from './components/ChartsGallery'
import ExportPdfButton from './components/ExportPdfButton'
import AiAnalysisStub from './components/AiAnalysisStub'
import { resetData } from './api'

export default function App() {
  const [dataLoaded, setDataLoaded] = useState(false)
  const [tableContext, setTableContext] = useState(null)
  const [analysisData, setAnalysisData] = useState(null)
  const [aiAnswer, setAiAnswer] = useState(null)
  const [aiProvider, setAiProvider] = useState(null)

  const onUploadSuccess = () => setDataLoaded(true)

  const handleReset = async () => {
    try {
      await resetData()
      setDataLoaded(false)
      setTableContext(null)
      setAnalysisData(null)
      setAiAnswer(null)
      setAiProvider(null)
    } catch {
      setDataLoaded(false)
      setTableContext(null)
      setAnalysisData(null)
      setAiAnswer(null)
      setAiProvider(null)
    }
  }

  return (
    <div className="app-container">
      <header className="app-header py-3 mb-4">
        <div className="container text-center">
          <h1 className="h3 mb-0">SheetsExplorer</h1>
          <p className="text-muted small mb-0">Загрузка таблиц XLSX, CSV, PDF — просмотр и анализ</p>
        </div>
      </header>
      <main className="container">
        <FileUpload onSuccess={onUploadSuccess} />
        {dataLoaded && (
          <>
            <div className="d-flex justify-content-end mb-2">
              <button type="button" className="btn btn-outline-secondary btn-sm" onClick={handleReset}>
                Сбросить данные
              </button>
            </div>
            <DataTable onTableDataLoad={setTableContext} />
            <AnalysisBlock onAnalysisLoad={setAnalysisData} />
            <ChartsGallery />
            <div className="d-flex gap-2 flex-wrap my-4">
              <ExportPdfButton aiAnswer={aiAnswer} aiProvider={aiProvider} />
              <AiAnalysisStub
                tableContext={tableContext}
                analysisData={analysisData}
                onAnswer={setAiAnswer}
                onProvider={setAiProvider}
              />
            </div>
          </>
        )}
      </main>
    </div>
  )
}
