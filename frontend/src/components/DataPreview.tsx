import type { AnalysisResponse } from '../types/analysis'

interface DataPreviewProps {
  analysis: AnalysisResponse
}

function formatCell(value: unknown): string {
  if (value === null || value === undefined) {
    return 'Empty'
  }

  if (typeof value === 'string' && value.trim() === '') {
    return 'Empty'
  }

  return String(value)
}

export function DataPreview({ analysis }: DataPreviewProps) {
  const previewRows = analysis.preview.slice(0, 10)

  return (
    <section className="card preview-card" aria-labelledby="preview-heading">
      <div className="card-header">
        <div>
          <p className="section-kicker">Data Preview</p>
          <h2 id="preview-heading">Original Data Preview</h2>
        </div>
      </div>

      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              {analysis.columns.map((column) => (
                <th key={column}>{column}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {previewRows.map((row, rowIndex) => (
              <tr key={`${rowIndex}-${Object.values(row).join('-')}`}>
                {analysis.columns.map((column) => {
                  const value = row[column]
                  const isEmpty = value === null || value === undefined || (typeof value === 'string' && value.trim() === '')

                  return (
                    <td key={`${rowIndex}-${column}`} className={isEmpty ? 'empty-cell' : ''}>
                      {formatCell(value)}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
