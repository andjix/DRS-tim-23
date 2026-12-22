import { useState, type FormEvent } from 'react'
import { ApiError } from '../api/client'
import { createComment } from '../api/trails'
import type { TrailComment } from '../types/trail'
import { validateComment, type FieldErrors } from '../validation/trail'
import type { UploadedImage } from '../api/uploads'
import ImageUpload from './ImageUpload'

type Props = {
  trailId: number
  onCreated: (comment: TrailComment) => void
}

// Form for a new comment: title, text and (later) an optional image.
export default function CommentForm({ trailId, onCreated }: Props) {
  const [title, setTitle] = useState('')
  const [text, setText] = useState('')
  const [image, setImage] = useState<UploadedImage | null>(null)
  const [errors, setErrors] = useState<FieldErrors>({})
  const [serverError, setServerError] = useState<string | null>(null)
  const [sending, setSending] = useState(false)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    const data = { title: title.trim(), text: text.trim(), image_path: image === null ? null : image.path }
    const found = validateComment(data)
    setErrors(found)
    setServerError(null)
    if (Object.keys(found).length > 0) {
      return
    }

    setSending(true)
    try {
      const comment = await createComment(trailId, data)
      setTitle('')
      setText('')
      setImage(null)
      onCreated(comment)
    } catch (error) {
      setServerError(error instanceof ApiError ? error.message : 'Komentar nije sačuvan')
    } finally {
      setSending(false)
    }
  }

  return (
    <form className="form" onSubmit={handleSubmit} noValidate>
      <label>
        Naslov
        <input value={title} maxLength={150} onChange={(event) => setTitle(event.target.value)} />
        {errors.title && <span className="error">{errors.title}</span>}
      </label>
      <label>
        Tekst
        <textarea value={text} rows={3} maxLength={2000} onChange={(event) => setText(event.target.value)} />
        {errors.text && <span className="error">{errors.text}</span>}
      </label>
      <ImageUpload label="Slika sa staze (opciono)" imageUrl={image === null ? null : image.url} onChange={setImage} />
      {serverError !== null && <p className="error">{serverError}</p>}
      <button type="submit" disabled={sending}>
        {sending ? 'Šaljem…' : 'Ostavi komentar'}
      </button>
    </form>
  )
}
