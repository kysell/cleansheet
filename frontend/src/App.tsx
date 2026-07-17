import { useState } from 'react'
import { AnalysisSummary } from './components/AnalysisSummary'
import { CleaningControls } from './components/CleaningControls'
import { CleaningPreview } from './components/CleaningPreview'
import { DataPreview } from './components/DataPreview'
import { FileUpload } from './components/FileUpload'
import { Header } from './components/Header'
import { IssueBreakdown } from './components/IssueBreakdown'
import {
  analyzeFile,
  downloadCleanedFile,
  downloadCleaningReport,
  previewCleaning,
} from './services/api'
import type { FileDownload } from './services/api'
import type { AnalysisResponse } from './types/analysis'
import type { CleaningOptions, CleaningPreviewResponse } from './types/cleaning'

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
  const [cleaningOptions, setCleaningOptions] = useState<CleaningOptions>({
    trimWhitespace: true,
    normalizeNames: true,
    normalizeEmails: true,
    normalizePhones: true,
    removeExactDuplicates: true,
    removeNormalizedDuplicates: true,
    removeFullyEmptyRows: true,
  })
  const [cleaningPreview, setCleaningPreview] = useState<CleaningPreviewResponse | null>(null)
  const [isDownloadingCleaned, setIsDownloadingCleaned] = useState(false)
  const [isDownloadingReport, setIsDownloadingReport] = useState(false)

  const triggerDownload = ({ blob, filename }: FileDownload) => {
    const objectUrl = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = objectUrl
    link.download = filename
    document.body.appendChild(link)
    link.click()
    link.remove()
    URL.revokeObjectURL(objectUrl)
  }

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
      setCleaningPreview(null)
    } catch (submissionError) {
      setAnalysis(null)
      setError(submissionError instanceof Error ? submissionError.message : 'The file could not be analyzed.')
    } finally {
      setIsLoading(false)
    }
  }

  const handlePreviewCleaning = async () => {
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
      const result = await previewCleaning(selectedFile, cleaningOptions)
      setCleaningPreview(result)
    } catch (submissionError) {
      setCleaningPreview(null)
      setError(submissionError instanceof Error ? submissionError.message : 'The file could not be cleaned.')
    } finally {
      setIsLoading(false)
    }
  }

  const handleDownloadCleaned = async () => {
    if (!selectedFile) {
      setError('Please choose a file to clean.')
      return
    }

    setIsDownloadingCleaned(true)
    setError(null)

    try {
      triggerDownload(await downloadCleanedFile(selectedFile, cleaningOptions))
    } catch (downloadError) {
      setError(downloadError instanceof Error ? downloadError.message : 'The cleaned file could not be downloaded.')
    } finally {
      setIsDownloadingCleaned(false)
    }
  }

  const handleDownloadReport = async () => {
    if (!selectedFile) {
      setError('Please choose a file to clean.')
      return
    }

    setIsDownloadingReport(true)
    setError(null)

    try {
      triggerDownload(await downloadCleaningReport(selectedFile, cleaningOptions))
    } catch (downloadError) {
      setError(downloadError instanceof Error ? downloadError.message : 'The cleaning report could not be downloaded.')
    } finally {
      setIsDownloadingReport(false)
    }
  }

  const resetState = () => {
    setSelectedFile(null)
    setError(null)
    setIsLoading(false)
    setIsDragging(false)
    setAnalysis(null)
    setCleaningPreview(null)
    setIsDownloadingCleaned(false)
    setIsDownloadingReport(false)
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
            <CleaningControls
              options={cleaningOptions}
              onChange={setCleaningOptions}
              onPreview={handlePreviewCleaning}
              isLoading={isLoading}
            />
            {error ? <p className="error-text" role="alert">{error}</p> : null}
            {cleaningPreview ? (
              <CleaningPreview
                preview={cleaningPreview}
                onDownloadCleaned={handleDownloadCleaned}
                onDownloadReport={handleDownloadReport}
                isDownloadingCleaned={isDownloadingCleaned}
                isDownloadingReport={isDownloadingReport}
              />
            ) : null}
          </>
        )}
      </main>
    </div>
  )
}

export default App
