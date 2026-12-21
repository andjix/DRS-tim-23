import { useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { register } from '../api/auth'
import { ApiError } from '../api/client'
import Field from '../components/Field'
import { useAuth } from '../context/AuthContext'
import { GENDER_LABELS, type Gender } from '../types/user'
import type { FieldErrors } from '../validation/trail'
import { todayText, validateRegistration, type RegisterForm } from '../validation/user'

const GENDERS = Object.keys(GENDER_LABELS) as Gender[]

const EMPTY_FORM: RegisterForm = {
  first_name: '',
  last_name: '',
  email: '',
  password: '',
  password_repeat: '',
  birth_date: '',
  gender: '',
  country: '',
  street: '',
  street_number: '',
}

// Registration form; a new user gets the hiker role on the Engine and then logs in.
export default function RegisterPage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState<RegisterForm>(EMPTY_FORM)
  const [errors, setErrors] = useState<FieldErrors>({})
  const [serverError, setServerError] = useState<string | null>(null)
  const [sending, setSending] = useState(false)

  if (user !== null) {
    return <Navigate to="/trails" replace />
  }

  function setField(field: keyof RegisterForm, value: string) {
    setForm((current) => ({ ...current, [field]: value }))
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    const found = validateRegistration(form)
    setErrors(found)
    setServerError(null)
    if (Object.keys(found).length > 0) {
      setServerError('Proverite označena polja')
      return
    }

    setSending(true)
    try {
      const created = await register({
        first_name: form.first_name.trim(),
        last_name: form.last_name.trim(),
        email: form.email.trim(),
        password: form.password,
        birth_date: form.birth_date,
        gender: form.gender as Gender,
        country: form.country.trim(),
        street: form.street.trim(),
        street_number: form.street_number.trim(),
      })
      // LoginPage fills in the email and shows that the account was created.
      navigate('/login', { state: { registeredEmail: created.email } })
    } catch (error) {
      if (error instanceof ApiError) {
        // Messages of the Engine land under the same fields (e.g. the email is already taken).
        setErrors(error.details)
        setServerError(Object.keys(error.details).length > 0 ? 'Proverite označena polja' : error.message)
      } else {
        setServerError('Server trenutno nije dostupan, pokušajte ponovo')
      }
    } finally {
      setSending(false)
    }
  }

  return (
    <>
      <h2>Registracija</h2>
      <form className="form" onSubmit={handleSubmit} noValidate>
        <div className="form-row">
          <Field label="Ime" error={errors.first_name}>
            <input
              value={form.first_name}
              maxLength={50}
              autoComplete="given-name"
              onChange={(event) => setField('first_name', event.target.value)}
            />
          </Field>
          <Field label="Prezime" error={errors.last_name}>
            <input
              value={form.last_name}
              maxLength={50}
              autoComplete="family-name"
              onChange={(event) => setField('last_name', event.target.value)}
            />
          </Field>
        </div>

        <Field label="Email" error={errors.email}>
          <input
            type="email"
            value={form.email}
            maxLength={120}
            autoComplete="email"
            onChange={(event) => setField('email', event.target.value)}
          />
        </Field>

        <div className="form-row">
          <Field label="Lozinka" error={errors.password}>
            <input
              type="password"
              value={form.password}
              autoComplete="new-password"
              onChange={(event) => setField('password', event.target.value)}
            />
            <small className="muted">Bar 8 karaktera, jedno slovo i jedan broj</small>
          </Field>
          <Field label="Ponovite lozinku" error={errors.password_repeat}>
            <input
              type="password"
              value={form.password_repeat}
              autoComplete="new-password"
              onChange={(event) => setField('password_repeat', event.target.value)}
            />
          </Field>
        </div>

        <div className="form-row">
          <Field label="Datum rođenja" error={errors.birth_date}>
            <input
              type="date"
              value={form.birth_date}
              max={todayText()}
              autoComplete="bday"
              onChange={(event) => setField('birth_date', event.target.value)}
            />
          </Field>
          <Field label="Pol" error={errors.gender}>
            <select value={form.gender} onChange={(event) => setField('gender', event.target.value)}>
              <option value="">Izaberite…</option>
              {GENDERS.map((gender) => (
                <option key={gender} value={gender}>
                  {GENDER_LABELS[gender]}
                </option>
              ))}
            </select>
          </Field>
        </div>

        <Field label="Država" error={errors.country}>
          <input
            value={form.country}
            maxLength={60}
            autoComplete="country-name"
            onChange={(event) => setField('country', event.target.value)}
          />
        </Field>
        <div className="form-row">
          <Field label="Ulica" error={errors.street}>
            <input value={form.street} maxLength={100} onChange={(event) => setField('street', event.target.value)} />
          </Field>
          <Field label="Broj" error={errors.street_number}>
            <input
              value={form.street_number}
              maxLength={10}
              onChange={(event) => setField('street_number', event.target.value)}
            />
          </Field>
        </div>

        {serverError !== null && (
          <p className="error" role="alert">
            {serverError}
          </p>
        )}
        <button type="submit" disabled={sending}>
          {sending ? 'Pravim nalog…' : 'Registruj se'}
        </button>
      </form>
      <p>
        Već imate nalog? <Link to="/login">Prijavite se</Link>
      </p>
    </>
  )
}
