import { apiFetch } from './client'

// Calls of the upload routes on the Engine (/api/uploads).

export type UploadedImage = {
    // File name that is saved in the database (image_path).
    path: string
    // Address of the image on the Engine, without the host.
    url: string
}

export function uploadImage(file: File): Promise<UploadedImage> {
    const body = new FormData()
    body.append('file', file)
    return apiFetch<UploadedImage>('/api/uploads', { method: 'POST', body })
}