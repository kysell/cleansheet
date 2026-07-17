import type { ChangeEvent, DragEvent } from 'react'

interface FileUploadProps {
  selectedFile: File | null
  error: string | null
  isLoading: boolean
  isDragging: boolean
  onFileSelect: (file: File | null) => void
  onAnalyze: () => void
  onDragStateChange: (isDragging: boolean) => void
}

export function FileUpload({
  selectedFile,
  error,
  isLoading,
  isDragging,
  onFileSelect,
  onAnalyze,
  onDragStateChange,
}: FileUploadProps) {
  const handleFileInput = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] ?? null
    onFileSelect(file)
    event.target.value = ''
  }

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    onDragStateChange(false)
    const droppedFile = event.dataTransfer.files?.[0] ?? null
    onFileSelect(droppedFile)
  }

  return (
    <section className="card upload-card" aria-labelledby="upload-heading">
      <div className="card-header">
        <div>
          <p className="section-kicker">Upload a file</p>
          <h2 id="upload-heading">Analyze a CSV or Excel file</h2>
        </div>
      </div>

      <div
        className={`upload-zone ${isDragging ? 'dragging' : ''}`}
        onDragOver={(event) => {
          event.preventDefault()
          onDragStateChange(true)
        }}
        onDragEnter={(event) => {
          event.preventDefault()
          onDragStateChange(true)
        }}
        onDragLeave={(event) => {
          event.preventDefault()
          onDragStateChange(false)
        }}
        onDrop={handleDrop}
      >
        <p className="upload-icon">⬆</p>
        <h3>Drop your file here</h3>
        <p>Or browse from your device to begin a new analysis.</p>
        <label className="button button-secondary" htmlFor="file-input">
          Choose file
        </label>
        <input id="file-input" type="file" accept=".csv,.xlsx" onChange={handleFileInput} />
        <div className="upload-meta">
          <span>Supported formats: CSV and XLSX</span>
          <span>Maximum size: 10 MB</span>
        </div>
      </div>

      {selectedFile ? (
        <div className="selected-file-pill" role="status">
          <strong>Selected file:</strong> {selectedFile.name}
        </div>
      ) : null}

      {error ? <p className="error-text">{error}</p> : null}

      <button type="button" className="button" onClick={onAnalyze} disabled={!selectedFile || isLoading}>
        {isLoading ? 'Analyzing…' : 'Analyze file'}
      </button>
    </section>
  )
}
