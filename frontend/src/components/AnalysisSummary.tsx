import type { AnalysisResponse } from '../types/analysis'

interface AnalysisSummaryProps {
  analysis: AnalysisResponse
  selectedFile: File | null
  onAnalyzeAnother: () => void
}

export function AnalysisSummary({
  analysis,
  selectedFile,
  onAnalyzeAnother,
}: AnalysisSummaryProps) {
  const summaryCards = [
    { label: 'Rows', value: analysis.rowCount.toLocaleString() },
    { label: 'Columns', value: analysis.columnCount.toLocaleString() },
    { label: 'Duplicate Rows', value: analysis.duplicateRowCount.toLocaleString() },
    { label: 'Empty Cells', value: analysis.emptyCellCount.toLocaleString() },
    { label: 'Invalid Emails', value: analysis.invalidEmailCount.toLocaleString() },
  ]

  const formatFileSize = (size: number) => {
    if (size < 1024) {
      return `${size} B`
    }

    if (size < 1024 * 1024) {
      return `${(size / 1024).toFixed(2)} KB`
    }

    return `${(size / (1024 * 1024)).toFixed(2)} MB`
  }

  return (
    <section className="card results-card" aria-labelledby="summary-heading">
      <div className="card-header">
        <div>
          <p className="section-kicker">Analysis complete</p>
          <h2 id="summary-heading">Quality Overview</h2>
        </div>
        <div className="button-row">
          <button type="button" className="button" onClick={onAnalyzeAnother}>
            Analyze another file
          </button>
        </div>
      </div>

      <div className="file-info-grid">
        <div>
          <p className="info-label">Filename</p>
          <p className="info-value">{analysis.filename}</p>
        </div>
        <div>
          <p className="info-label">File type</p>
          <p className="info-value">{analysis.fileType.toUpperCase()}</p>
        </div>
        <div>
          <p className="info-label">File size</p>
          <p className="info-value">{selectedFile ? formatFileSize(selectedFile.size) : '—'}</p>
        </div>
      </div>

      <div className="summary-grid">
        {summaryCards.map((card) => (
          <article key={card.label} className="summary-card">
            <p className="summary-value">{card.value}</p>
            <p className="summary-label">{card.label}</p>
          </article>
        ))}
      </div>
    </section>
  )
}
