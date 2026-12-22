import { checkText, type FieldErrors } from './trail'

// Same rules as on the Engine (validation/role_request_validators.py).

const REASON_MIN_LENGTH = 5
export const REASON_MAX_LENGTH = 500

export function validateRejection(reason: string): FieldErrors {
  const errors: FieldErrors = {}
  checkText(errors, 'reason', reason, REASON_MAX_LENGTH)
  if (errors.reason === undefined && reason.trim().length < REASON_MIN_LENGTH) {
    errors.reason = `Razlog mora imati bar ${REASON_MIN_LENGTH} karaktera`
  }
  return errors
}
