import { useState } from 'react'
import { AnalysisSummary } from './components/AnalysisSummary'
import { DataPreview } from './components/DataPreview'
import { FileUpload } from './components/FileUpload'
import { Header } from './components/Header'
import { IssueBreakdown } from './components/IssueBreakdown'
import { analyzeFile } from './services/api'
import type { AnalysisResponse } from './types/analysis'

const MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024

function getFileError(file: File | null) {
  if (!file) {
    return 'Please choose a file to analyze.'
  }

  if (file.size === 0) {
    return 'The selected file is empty. Please choose a non-empty file.'
  }

  if (file.size > MAX_FILE_SIZE_BYTES) {
    return 'The selected file exceeds the 10 MB limit.'
  }

  const extension = file.name.split('.').pop()?.toLowerCase()
  if (extension !== 'csv' && extension !== 'xlsx') {
    return 'Unsupported file type. Please upload a CSV or XLSX file.'
  }

  return null
}

function App() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [isDragging, setIsDragging] = useState(false)
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null)

  const handleFileSelection = (file: File | null) => {
    setSelectedFile(file)
    setError(getFileError(file))
    if (file) {
      setAnalysis(null)
    }
  }

  const handleAnalyze = async () => {
    const validationError = getFileError(selectedFile)
    if (validationError) {
      setError(validationError)
      return
    }

    if (!selectedFile) {
      return
    }

    setIsLoading(true)
    setError(null)

    try {
      const result = await analyzeFile(selectedFile)
      setAnalysis(result)
    } catch (submissionError) {
      setAnalysis(null)
      setError(submissionError instanceof Error ? submissionError.message : 'The file could not be analyzed.')
    } finally {
      setIsLoading(false)
    }
  }

  const resetState = () => {
    setSelectedFile(null)
    setError(null)
    setIsLoading(false)
    setIsDragging(false)
    setAnalysis(null)
  }

  return (
    <div className="page-shell">
      <Header />

      <main className="content-stack">
        {!analysis ? (
          <FileUpload
            selectedFile={selectedFile}
            error={error}
            isLoading={isLoading}
            isDragging={isDragging}
            onFileSelect={handleFileSelection}
            onAnalyze={handleAnalyze}
            onDragStateChange={setIsDragging}
          />
        ) : (
          <>
            <AnalysisSummary
              analysis={analysis}
              selectedFile={selectedFile}
              onAnalyzeAnother={resetState}
            />
            <IssueBreakdown analysis={analysis} />
            <DataPreview analysis={analysis} />
          </>
        )}
      </main>
    </div>
  )
}

export default App
