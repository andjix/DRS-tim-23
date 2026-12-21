import { REQUIRED, checkText, type FieldErrors } from './trail'

// Same rules as on the Engine (validation/validators.py, PLAN_RADA.md 2.11).
// Every function returns {field: message}; an empty object means the data is valid.

const EMAIL_PATTERN = /^[^@\s]+@[^@\s]+\.[^@\s]+$/
const EMAIL_MAX_LENGTH = 120

export function checkEmail(errors: FieldErrors, field: string, value: string): void {
  checkText(errors, field, value, EMAIL_MAX_LENGTH)
  if (errors[field] === undefined && !EMAIL_PATTERN.test(value.trim())) {
    errors[field] = 'Email nije ispravan'
  }
}

// The password rules are checked only at registration; here it just must not be empty.
export function validateLogin(email: string, password: string): FieldErrors {
  const errors: FieldErrors = {}
  checkEmail(errors, 'email', email)
  if (password === '') {
    errors.password = REQUIRED
  }
  return errors
}
