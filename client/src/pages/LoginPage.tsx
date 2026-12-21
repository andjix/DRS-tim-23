import { useState, type FormEvent } from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { ApiError } from '../api/client'
import { useAuth } from '../context/AuthContext'
import type { FieldErrors } from '../validation/trail'
import { validateLogin } from '../validation/user'

// Login form; shows how many attempts are left and how long the account is blocked.
export default function LoginPage() {
  const { user, login } = useAuth()
  const location = useLocation()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [errors, setErrors] = useState<FieldErrors>({})
  const [serverError, setServerError] = useState<string | null>(null)
  const [attemptsLeft, setAttemptsLeft] = useState<number | null>(null)
  const [sending, setSending] = useState(false)

  // After the login (or when already logged in): back to the page that asked for it, or to the trails.
  if (user !== null) {
    const from = (location.state as { from?: string } | null)?.from ?? '/trails'
    return <Navigate to={from} replace />
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    const found = validateLogin(email, password)
    setErrors(found)
    setServerError(null)
    setAttemptsLeft(null)
    if (Object.keys(found).length > 0) {
      return
    }

    setSending(true)
    try {
      await login(email.trim(), password)
    } catch (error) {
      if (error instanceof ApiError) {
        // For a blocked account (429) the message already says how many minutes are left.
        setErrors(error.details)
        setServerError(error.message)
        setAttemptsLeft(error.attemptsLeft)
      } else {
        setServerError('Server trenutno nije dostupan, pokušajte ponovo')
      }
      setPassword('')
    } finally {
      setSending(false)
    }
  }

  return (
    <>
      <h2>Prijava</h2>
      <form className="form" onSubmit={handleSubmit} noValidate>
        <label>
          Email
          <input
            type="email"
            value={email}
            maxLength={120}
            autoComplete="email"
            onChange={(event) => setEmail(event.target.value)}
          />
          {errors.email && <span className="error">{errors.email}</span>}
        </label>
        <label>
          Lozinka
          <input
            type="password"
            value={password}
            autoComplete="current-password"
            onChange={(event) => setPassword(event.target.value)}
          />
          {errors.password && <span className="error">{errors.password}</span>}
        </label>
        {serverError !== null && (
          <p className="error" role="alert">
            {serverError}
            {attemptsLeft !== null && ` (preostalo pokušaja: ${attemptsLeft})`}
          </p>
        )}
        <button type="submit" disabled={sending}>
          {sending ? 'Prijavljujem…' : 'Prijavi se'}
        </button>
      </form>
    </>
  )
}
