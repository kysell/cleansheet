export interface AnalysisResponse {
  filename: string
  fileType: string
  rowCount: number
  columnCount: number
  columns: string[]
  preview: Array<Record<string, unknown>>
  duplicateRowCount: number
  emptyCellCount: number
  emptyCellsByColumn: Record<string, number>
  detectedEmailColumns: string[]
  invalidEmailCount: number
  invalidEmailsByColumn: Record<string, string[]>
}
