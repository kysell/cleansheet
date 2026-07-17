import type { AnalysisResponse } from '../types/analysis'
import type { CleaningOptions, CleaningPreviewResponse } from '../types/cleaning'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000'

export interface FileDownload {
  blob: Blob
  filename: string
}

function getErrorMessage(payload: unknown, fallback = 'The file could not be analyzed. Please try again.'): string {
  if (typeof payload === 'string') {
    return payload
  }

  if (payload && typeof payload === 'object') {
    const record = payload as { detail?: unknown; message?: unknown }

    if (typeof record.detail === 'string') {
      return record.detail
    }

    if (Array.isArray(record.detail)) {
      const details = record.detail
        .map((item) => {
          if (typeof item === 'string') {
            return item
          }
          if (item && typeof item === 'object') {
            const nested = item as { msg?: string }
            return nested.msg ?? 'The request failed.'
          }
          return 'The request failed.'
        })
        .join(' ')
      return details
    }

    if (typeof record.message === 'string') {
      return record.message
    }
  }

  return fallback
}

function createCleaningFormData(file: File, options: CleaningOptions) {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('options', JSON.stringify(options))
  return formData
}

function getDownloadFilename(contentDisposition: string | null, fallback: string) {
  if (!contentDisposition) {
    return fallback
  }

  const encodedMatch = contentDisposition.match(/filename\*=UTF-8''([^;]+)/i)
  if (encodedMatch?.[1]) {
    try {
      return decodeURIComponent(encodedMatch[1])
    } catch {
      return encodedMatch[1]
    }
  }

  const filenameMatch = contentDisposition.match(/filename="?([^";]+)"?/i)
  return filenameMatch?.[1] ?? fallback
}

async function requestDownload(
  path: string,
  file: File,
  options: CleaningOptions,
  fallbackFilename: string,
): Promise<FileDownload> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: 'POST',
    body: createCleaningFormData(file, options),
  })

  if (!response.ok) {
    const payload = await response.json().catch(() => null)
    throw new Error(getErrorMessage(payload, 'The download could not be prepared. Please try again.'))
  }

  return {
    blob: await response.blob(),
    filename: getDownloadFilename(response.headers.get('Content-Disposition'), fallbackFilename),
  }
}

export async function analyzeFile(file: File): Promise<AnalysisResponse> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(`${API_BASE_URL}/api/files/analyze`, {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    const payload = await response.json().catch(() => null)
    throw new Error(getErrorMessage(payload))
  }

  return response.json() as Promise<AnalysisResponse>
}

export async function previewCleaning(file: File, options: CleaningOptions): Promise<CleaningPreviewResponse> {
  const response = await fetch(`${API_BASE_URL}/api/files/clean-preview`, {
    method: 'POST',
    body: createCleaningFormData(file, options),
  })

  if (!response.ok) {
    const payload = await response.json().catch(() => null)
    throw new Error(getErrorMessage(payload))
  }

  return response.json() as Promise<CleaningPreviewResponse>
}

export function downloadCleanedFile(file: File, options: CleaningOptions): Promise<FileDownload> {
  return requestDownload('/api/files/clean-download', file, options, 'cleaned_file')
}

export function downloadCleaningReport(file: File, options: CleaningOptions): Promise<FileDownload> {
  return requestDownload('/api/files/report-download', file, options, 'cleaning_report.csv')
}
