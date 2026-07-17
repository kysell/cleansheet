import type { CleaningOptions } from '../types/cleaning'

interface CleaningControlsProps {
  options: CleaningOptions
  onChange: (options: CleaningOptions) => void
  onPreview: () => void
  isLoading: boolean
}

const OPTION_FIELDS: Array<{ key: keyof CleaningOptions; label: string; description: string }> = [
  { key: 'trimWhitespace', label: 'Trim whitespace', description: 'Collapse surrounding spaces in text values.' },
  { key: 'normalizeNames', label: 'Normalize names', description: 'Title-case names in name-like columns.' },
  { key: 'normalizeEmails', label: 'Normalize emails', description: 'Lowercase email addresses.' },
  { key: 'normalizePhones', label: 'Normalize phones', description: 'Strip separators from phone values.' },
  { key: 'removeExactDuplicates', label: 'Remove exact duplicates', description: 'Drop rows that are identical after the current cleaning pass.' },
  { key: 'removeNormalizedDuplicates', label: 'Remove normalized duplicates', description: 'Keep only the first row for each normalized value set.' },
  { key: 'removeFullyEmptyRows', label: 'Remove fully empty rows', description: 'Drop rows that are blank across all columns.' },
]

export function CleaningControls({ options, onChange, onPreview, isLoading }: CleaningControlsProps) {
  const handleToggle = (key: keyof CleaningOptions) => {
    onChange({ ...options, [key]: !options[key] })
  }

  return (
    <section className="card" aria-labelledby="cleaning-heading">
      <div className="section-header">
        <div>
          <p className="eyebrow">Deterministic cleanup</p>
          <h2 id="cleaning-heading">Choose your cleaning rules</h2>
        </div>
        <button type="button" className="button" onClick={onPreview} disabled={isLoading}>
          {isLoading ? 'Preparing preview…' : 'Preview cleanup'}
        </button>
      </div>

      <div className="checklist">
        {OPTION_FIELDS.map((field) => (
          <label key={field.key} className="check-item">
            <input
              type="checkbox"
              checked={Boolean(options[field.key])}
              onChange={() => handleToggle(field.key)}
            />
            <span>
              <strong>{field.label}</strong>
              <br />
              <small>{field.description}</small>
            </span>
          </label>
        ))}
      </div>
    </section>
  )
}
