import { useEffect, useState, type FormEvent } from 'react'
import { ApiError } from '../api/client'
import { getMe, setProfileImage, updateMe } from '../api/users'
import Field from '../components/Field'
import { useAuth } from '../context/AuthContext'
import { GENDER_LABELS, type Gender, type User } from '../types/user'
import type { FieldErrors } from '../validation/trail'
import { checkEmail, checkProfileFields, todayText, type ProfileFields } from '../validation/user'
import type { UploadedImage } from '../api/uploads'
import ImageUpload from '../components/ImageUpload'
import RoleRequestButton from '../components/RoleRequestButton'

const GENDERS = Object.keys(GENDER_LABELS) as Gender[]

type ProfileForm = ProfileFields & { email: string }

function formFromUser(user: User): ProfileForm {
  return {
    first_name: user.first_name,
    last_name: user.last_name,
    email: user.email,
    birth_date: user.birth_date,
    gender: user.gender,
    country: user.country,
    street: user.street,
    street_number: user.street_number,
  }
}

// The logged-in user sees and edits all profile data (the route is protected in App.tsx).
export default function ProfilePage() {
  const { refreshRole, hasRole } = useAuth()
  const [form, setForm] = useState<ProfileForm | null>(null)
  const [errors, setErrors] = useState<FieldErrors>({})
  const [serverError, setServerError] = useState<string | null>(null)
  const [message, setMessage] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)
  const [imageUrl, setImageUrl] = useState<string | null>(null)

  useEffect(() => {
    let ignore = false
    getMe()
      .then((me) => {
        if (!ignore) {
            setForm(formFromUser(me))
            setImageUrl(me.image_url)
        }
      })
      .catch(() => {
        if (!ignore) {
          setServerError('Profil ne može da se učita')
        }
      })
    return () => {
      ignore = true
    }
  }, [])

  if (form === null) {
    return serverError === null ? <p>Učitavam profil…</p> : <p className="error">{serverError}</p>
  }

  function setField(field: keyof ProfileForm, value: string) {
    setForm((current) => (current === null ? current : { ...current, [field]: value }))
    setMessage(null)
  }

  async function handleImage(image: UploadedImage | null) {
    const saved = await setProfileImage(image === null ? null : image.path)
    setImageUrl(saved.image_url)
    await refreshRole().catch(() => undefined)
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (form === null) {
      return
    }
    const found: FieldErrors = {}
    checkProfileFields(found, form)
    checkEmail(found, 'email', form.email)
    setErrors(found)
    setServerError(null)
    setMessage(null)
    if (Object.keys(found).length > 0) {
      setServerError('Proverite označena polja')
      return
    }

    setSaving(true)
    try {
      const saved = await updateMe({ ...form, gender: form.gender as Gender })
      setForm(formFromUser(saved))
      setMessage('Profil je sačuvan')
      // Updates the user kept in AuthContext, so the name in the navigation changes too.
      await refreshRole().catch(() => undefined)
    } catch (error) {
      if (error instanceof ApiError) {
        setErrors(error.details)
        setServerError(error.message)
      } else {
        setServerError('Server trenutno nije dostupan, pokušajte ponovo')
      }
    } finally {
      setSaving(false)
    }
  }

  return (
    <>
      <h2>Moj profil</h2>
      {hasRole('hiker') && (
        <>
          <h3>Uloga autora</h3>
          <RoleRequestButton />
        </>
      )}
      <ImageUpload label="Slika profila" imageUrl={imageUrl} onChange={handleImage} />
      <form className="form" onSubmit={handleSubmit} noValidate>
        <Field label="Ime" error={errors.first_name}>
          <input value={form.first_name} maxLength={50} onChange={(e) => setField('first_name', e.target.value)} />
        </Field>
        <Field label="Prezime" error={errors.last_name}>
          <input value={form.last_name} maxLength={50} onChange={(e) => setField('last_name', e.target.value)} />
        </Field>
        <Field label="Email" error={errors.email}>
          <input type="email" value={form.email} maxLength={120} onChange={(e) => setField('email', e.target.value)} />
        </Field>
        <Field label="Datum rođenja" error={errors.birth_date}>
          <input
            type="date"
            value={form.birth_date}
            max={todayText()}
            onChange={(e) => setField('birth_date', e.target.value)}
          />
        </Field>
        <Field label="Pol" error={errors.gender}>
          <select value={form.gender} onChange={(e) => setField('gender', e.target.value)}>
            {GENDERS.map((gender) => (
              <option key={gender} value={gender}>
                {GENDER_LABELS[gender]}
              </option>
            ))}
          </select>
        </Field>
        <Field label="Država" error={errors.country}>
          <input value={form.country} maxLength={60} onChange={(e) => setField('country', e.target.value)} />
        </Field>
        <Field label="Ulica" error={errors.street}>
          <input value={form.street} maxLength={100} onChange={(e) => setField('street', e.target.value)} />
        </Field>
        <Field label="Broj" error={errors.street_number}>
          <input value={form.street_number} maxLength={10} onChange={(e) => setField('street_number', e.target.value)} />
        </Field>

        {serverError !== null && <p className="error">{serverError}</p>}
        {message !== null && <p role="status">{message}</p>}
        <button type="submit" disabled={saving}>
          {saving ? 'Čuvam…' : 'Sačuvaj izmene'}
        </button>
      </form>
    </>
  )
}