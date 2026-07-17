import type { CleaningPreviewResponse } from '../types/cleaning'

interface CleaningPreviewProps {
  preview: CleaningPreviewResponse
  onDownloadCleaned: () => void
  onDownloadReport: () => void
  isDownloadingCleaned: boolean
  isDownloadingReport: boolean
}

function formatChangeLabel(count: number, singular: string, plural: string) {
  return count === 1 ? `1 ${singular}` : `${count} ${plural}`
}

export function CleaningPreview({
  preview,
  onDownloadCleaned,
  onDownloadReport,
  isDownloadingCleaned,
  isDownloadingReport,
}: CleaningPreviewProps) {
  const duplicatesRemoved =
    preview.changes.exactDuplicateRowsRemoved + preview.changes.normalizedDuplicateRowsRemoved
  const emptyRowsRemoved = preview.changes.fullyEmptyRowsRemoved
  const cellsNormalized =
    preview.changes.whitespaceCellsTrimmed +
    preview.changes.nameCellsNormalized +
    preview.changes.emailCellsNormalized +
    preview.changes.phoneCellsNormalized

  const appliedChanges = [
    preview.changes.whitespaceCellsTrimmed > 0
      ? `${formatChangeLabel(preview.changes.whitespaceCellsTrimmed, 'whitespace cell trimmed', 'whitespace cells trimmed')}`
      : null,
    preview.changes.nameCellsNormalized > 0
      ? `${formatChangeLabel(preview.changes.nameCellsNormalized, 'name cell normalized', 'name cells normalized')}`
      : null,
    preview.changes.emailCellsNormalized > 0
      ? `${formatChangeLabel(preview.changes.emailCellsNormalized, 'email cell normalized', 'email cells normalized')}`
      : null,
    preview.changes.phoneCellsNormalized > 0
      ? `${formatChangeLabel(preview.changes.phoneCellsNormalized, 'phone cell normalized', 'phone cells normalized')}`
      : null,
    preview.changes.exactDuplicateRowsRemoved > 0
      ? `${formatChangeLabel(preview.changes.exactDuplicateRowsRemoved, 'exact duplicate removed', 'exact duplicates removed')}`
      : null,
    preview.changes.normalizedDuplicateRowsRemoved > 0
      ? `${formatChangeLabel(preview.changes.normalizedDuplicateRowsRemoved, 'normalized duplicate removed', 'normalized duplicates removed')}`
      : null,
    preview.changes.fullyEmptyRowsRemoved > 0
      ? `${formatChangeLabel(preview.changes.fullyEmptyRowsRemoved, 'empty row removed', 'empty rows removed')}`
      : null,
  ].filter(Boolean)

  return (
    <section className="card">
      <div className="section-header">
        <div>
          <p className="eyebrow">Preview</p>
          <h2>Cleaned Data Preview</h2>
        </div>
        <div className="summary-pill">
          {preview.rowsAfter} rows • {preview.columns.length} columns
        </div>
      </div>

      <div className="metric-grid">
        <div className="metric-card">
          <span className="metric-label">Rows Before</span>
          <strong>{preview.rowsBefore}</strong>
        </div>
        <div className="metric-card">
          <span className="metric-label">Rows After</span>
          <strong>{preview.rowsAfter}</strong>
        </div>
        <div className="metric-card">
          <span className="metric-label">Duplicates Removed</span>
          <strong>{duplicatesRemoved}</strong>
        </div>
        <div className="metric-card">
          <span className="metric-label">Empty Rows Removed</span>
          <strong>{emptyRowsRemoved}</strong>
        </div>
        <div className="metric-card">
          <span className="metric-label">Cells Normalized</span>
          <strong>{cellsNormalized}</strong>
        </div>
      </div>

      {appliedChanges.length > 0 ? (
        <div className="change-section">
          <h3>Changes Applied</h3>
          <ul className="change-list">
            {appliedChanges.map((change) => (
              <li key={change} className="change-item">
                {change}
              </li>
            ))}
          </ul>
        </div>
      ) : null}

      <div className="button-row download-actions">
        <button
          type="button"
          className="button"
          onClick={onDownloadCleaned}
          disabled={isDownloadingCleaned}
        >
          {isDownloadingCleaned ? 'Preparing cleaned file…' : 'Download Cleaned File'}
        </button>
        <button
          type="button"
          className="button button-secondary"
          onClick={onDownloadReport}
          disabled={isDownloadingReport}
        >
          {isDownloadingReport ? 'Preparing report…' : 'Download Cleaning Report'}
        </button>
      </div>

      <div className="table-shell">
        <table className="data-table">
          <thead>
            <tr>
              {preview.columns.map((column) => (
                <th key={column}>{column}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {preview.preview.map((row, index) => (
              <tr key={`${index}-${JSON.stringify(row)}`}>
                {preview.columns.map((column) => (
                  <td key={`${column}-${index}`}>{String(row[column] ?? '')}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
