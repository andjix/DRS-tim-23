import { useState, type ChangeEvent } from 'react'
import { API_URL, ApiError } from '../api/client'
import { uploadImage, type UploadedImage } from '../api/uploads'

const MAX_SIZE_MB = 5

type Props = {
    label: string
    // Current image (image_url from the Engine) or null.
    imageUrl: string | null
    // Gets the new image, or null when the image is removed.
    onChange: (image: UploadedImage | null) => void | Promise<void>
}

// Chooses an image, uploads it at once and shows the preview.
export default function ImageUpload({ label, imageUrl, onChange }: Props) {
    const [error, setError] = useState<string | null>(null)
    const [busy, setBusy] = useState(false)

    async function run(action: () => Promise<void>) {
        setBusy(true)
        setError(null)
        try {
            await action()
        } catch (reason) {
            setError(reason instanceof ApiError ? reason.message : 'Slika nije sačuvana')
        } finally {
            setBusy(false)
        }
    }

    function handleFile(event: ChangeEvent<HTMLInputElement>) {
        const file = event.target.files?.[0]
        // Cleared, so the same file can be chosen again.
        event.target.value = ''
        if (file === undefined) {
            return
        }
        if (file.size > MAX_SIZE_MB * 1024 * 1024) {
            setError(`Slika može imati najviše ${MAX_SIZE_MB} MB`)
            return
        }
        void run(async () => onChange(await uploadImage(file)))
    }

    return (
        <div className="image-upload">
            {imageUrl !== null && <img src={`${API_URL}${imageUrl}`} alt={label} />}
            <label>
                {label} <input type="file" accept=".jpg,.jpeg,.png,.webp" onChange={handleFile} disabled={busy} />
            </label>
            {imageUrl !== null && (
                <button type="button" className="danger" onClick={() => void run(async () => onChange(null))} disabled={busy}>
                    Ukloni sliku
                </button>
            )}
            {busy && <p>Čuvam sliku…</p>}
            {error !== null && <p className="error">{error}</p>}
        </div>
    )
}