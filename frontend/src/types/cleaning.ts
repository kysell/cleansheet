export interface CleaningChanges {
  whitespaceCellsTrimmed: number
  nameCellsNormalized: number
  emailCellsNormalized: number
  phoneCellsNormalized: number
  exactDuplicateRowsRemoved: number
  normalizedDuplicateRowsRemoved: number
  fullyEmptyRowsRemoved: number
}

export interface CleaningPreviewResponse {
  filename: string
  columns: string[]
  rowsBefore: number
  rowsAfter: number
  preview: Array<Record<string, unknown>>
  changes: CleaningChanges
  invalidEmailCountAfter: number
  warnings: string[]
}

export interface CleaningOptions {
  trimWhitespace: boolean
  normalizeNames: boolean
  normalizeEmails: boolean
  normalizePhones: boolean
  removeExactDuplicates: boolean
  removeNormalizedDuplicates: boolean
  removeFullyEmptyRows: boolean
}
