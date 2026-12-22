import { useState, type FormEvent } from 'react'
import { ApiError } from '../api/client'
import { approveRoleRequest, rejectRoleRequest } from '../api/roleRequests'
import { STATUS_LABELS, type AdminRoleRequest } from '../types/roleRequest'
import { REASON_MAX_LENGTH, validateRejection } from '../validation/roleRequest'
import Field from './Field'

type Props = {
  request: AdminRoleRequest
  // Gets the request with the decision after the Engine saved it.
  onDecided: (request: AdminRoleRequest) => void
  // The request is not pending anymore (another admin was faster, or the user was deleted).
  onOutdated: (message: string) => void
}

function formatTime(value: string): string {
  return new Date(value).toLocaleString('sr-Latn-RS')
}

// One request in the admin list. A pending one has the buttons; rejecting opens the reason field.
export default function RoleRequestCard({ request, onDecided, onOutdated }: Props) {
  const [rejecting, setRejecting] = useState(false)
  const [reason, setReason] = useState('')
  const [reasonError, setReasonError] = useState<string | undefined>(undefined)
  const [serverError, setServerError] = useState<string | null>(null)
  const [sending, setSending] = useState(false)

  async function send(action: () => Promise<AdminRoleRequest>) {
    setSending(true)
    setServerError(null)
    try {
      onDecided(await action())
    } catch (error) {
      if (error instanceof ApiError && (error.status === 404 || error.status === 409)) {
        onOutdated(error.message)
      } else {
        setReasonError(error instanceof ApiError ? error.details.reason : undefined)
        setServerError(error instanceof ApiError ? error.message : 'Odluka nije sačuvana, pokušajte ponovo')
      }
    } finally {
      setSending(false)
    }
  }

  function handleReject(event: FormEvent) {
    event.preventDefault()
    const found = validateRejection(reason)
    setReasonError(found.reason)
    if (found.reason === undefined) {
      void send(() => rejectRoleRequest(request.id, reason.trim()))
    }
  }

  return (
    <li className="comment">
      <strong>
        {request.user.first_name} {request.user.last_name}
      </strong>{' '}
      <span className="muted">{request.user.email}</span>
      <p>
        <span className="badge">{STATUS_LABELS[request.status]}</span>
      </p>
      <p className="muted">
        Poslat: {formatTime(request.created_at)}
        {request.decided_at !== null && <>, odlučeno: {formatTime(request.decided_at)}</>}
      </p>
      {request.rejection_reason !== null && <p>Razlog odbijanja: {request.rejection_reason}</p>}

      {request.status === 'pending' && !rejecting && (
        <div className="actions">
          <button type="button" disabled={sending} onClick={() => void send(() => approveRoleRequest(request.id))}>
            Odobri
          </button>
          <button type="button" className="danger" disabled={sending} onClick={() => setRejecting(true)}>
            Odbij
          </button>
        </div>
      )}
      {request.status === 'pending' && rejecting && (
        <form className="form" onSubmit={handleReject} noValidate>
          <Field label="Razlog odbijanja (korisnik će ga videti)" error={reasonError}>
            <textarea
              value={reason}
              rows={2}
              maxLength={REASON_MAX_LENGTH}
              onChange={(event) => setReason(event.target.value)}
            />
          </Field>
          <div className="actions">
            <button type="submit" className="danger" disabled={sending}>
              Potvrdi odbijanje
            </button>
            <button type="button" disabled={sending} onClick={() => setRejecting(false)}>
              Odustani
            </button>
          </div>
        </form>
      )}
      {serverError !== null && <p className="error">{serverError}</p>}
    </li>
  )
}
