import type { AnalysisResponse } from '../types/analysis'
import type { CleaningOptions, CleaningPreviewResponse } from '../types/cleaning'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000'

function getErrorMessage(payload: unknown): string {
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

  return 'The file could not be analyzed. Please try again.'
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
  const formData = new FormData()
  formData.append('file', file)
  formData.append('options', JSON.stringify(options))

  const response = await fetch(`${API_BASE_URL}/api/files/clean-preview`, {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    const payload = await response.json().catch(() => null)
    throw new Error(getErrorMessage(payload))
  }

  return response.json() as Promise<CleaningPreviewResponse>
}
