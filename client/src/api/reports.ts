import { apiFetchBlob } from './client'

// Creates a new report on the Engine and returns the PDF file.
export function createReport(): Promise<Blob> {
  return apiFetchBlob('/api/admin/reports', { method: 'POST' })
}
