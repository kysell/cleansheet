import type { AnalysisResponse } from '../types/analysis'

interface IssueBreakdownProps {
  analysis: AnalysisResponse
}

function EmptyState({ title }: { title: string }) {
  return <p className="empty-state">No {title.toLowerCase()} found.</p>
}

export function IssueBreakdown({ analysis }: IssueBreakdownProps) {
  const emptyCellsEntries = Object.entries(analysis.emptyCellsByColumn).filter(([, value]) => value > 0)
  const invalidEmailEntries = Object.entries(analysis.invalidEmailsByColumn).filter(([, value]) => value.length > 0)

  return (
    <section className="card issue-card" aria-labelledby="issues-heading">
      <div className="card-header">
        <div>
          <p className="section-kicker">Issues found</p>
          <h2 id="issues-heading">Issues Found</h2>
        </div>
      </div>

      <div className="issues-grid">
        <article className="issue-panel">
          <h3>Empty Cells</h3>
          {emptyCellsEntries.length > 0 ? (
            <ul className="issue-list">
              {emptyCellsEntries.map(([column, count]) => (
                <li key={column}>
                  <span>{column}</span>
                  <strong>{count}</strong>
                </li>
              ))}
            </ul>
          ) : (
            <EmptyState title="empty cells" />
          )}
        </article>

        <article className="issue-panel">
          <h3>Invalid Emails</h3>
          {invalidEmailEntries.length > 0 ? (
            <ul className="issue-list">
              {invalidEmailEntries.map(([column, values]) => (
                <li key={column}>
                  <span>{column}</span>
                  <strong>{values.length}</strong>
                </li>
              ))}
            </ul>
          ) : (
            <EmptyState title="invalid emails" />
          )}
        </article>

        <article className="issue-panel">
          <h3>Detected Email Columns</h3>
          {analysis.detectedEmailColumns.length > 0 ? (
            <ul className="pill-list">
              {analysis.detectedEmailColumns.map((column) => (
                <li key={column}>{column}</li>
              ))}
            </ul>
          ) : (
            <EmptyState title="detected email columns" />
          )}
        </article>
      </div>
    </section>
  )
}
