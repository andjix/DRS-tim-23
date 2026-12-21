import type { Gender, RegisterInput } from '../types/user'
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

const PASSWORD_MIN_LENGTH = 8
const MIN_AGE_YEARS = 13

// State of the registration form; the repeated password is checked only here and is not sent.
export type RegisterForm = Omit<RegisterInput, 'gender'> & {
  gender: Gender | ''
  password_repeat: string
}

// Profile fields without the email and the password (registration and profile edit).
export type ProfileFields = Omit<RegisterForm, 'email' | 'password' | 'password_repeat'>

// Date of today in the browser's time zone, in the same format as <input type="date"> (YYYY-MM-DD).
export function todayText(): string {
  const now = new Date()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  return `${now.getFullYear()}-${month}-${day}`
}

function checkBirthDate(errors: FieldErrors, field: string, value: string): void {
  if (value === '') {
    errors[field] = REQUIRED
    return
  }
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    errors[field] = 'Datum nije ispravan'
    return
  }
  const today = todayText()
  if (value > today) {
    errors[field] = 'Datum ne sme biti u budućnosti'
    return
  }
  // Full years: one less if the birthday (MM-DD) has not come yet this year.
  const years = Number(today.slice(0, 4)) - Number(value.slice(0, 4)) - (today.slice(5) < value.slice(5) ? 1 : 0)
  if (years < MIN_AGE_YEARS) {
    errors[field] = `Morate imati bar ${MIN_AGE_YEARS} godina`
  }
}

function checkPassword(errors: FieldErrors, field: string, value: string): void {
  if (value === '') {
    errors[field] = REQUIRED
  } else if (value.length < PASSWORD_MIN_LENGTH) {
    errors[field] = `Lozinka mora imati bar ${PASSWORD_MIN_LENGTH} karaktera`
  } else if (!/[A-Za-z]/.test(value) || !/\d/.test(value)) {
    errors[field] = 'Lozinka mora imati bar jedno slovo i jedan broj'
  }
}

export function checkProfileFields(errors: FieldErrors, form: ProfileFields): void {
  checkText(errors, 'first_name', form.first_name, 50)
  checkText(errors, 'last_name', form.last_name, 50)
  checkBirthDate(errors, 'birth_date', form.birth_date)
  if (form.gender === '') {
    errors.gender = REQUIRED
  }
  checkText(errors, 'country', form.country, 60)
  checkText(errors, 'street', form.street, 100)
  checkText(errors, 'street_number', form.street_number, 10)
}

export function validateRegistration(form: RegisterForm): FieldErrors {
  const errors: FieldErrors = {}
  checkProfileFields(errors, form)
  checkEmail(errors, 'email', form.email)
  checkPassword(errors, 'password', form.password)
  if (form.password_repeat === '') {
    errors.password_repeat = REQUIRED
  } else if (form.password_repeat !== form.password) {
    errors.password_repeat = 'Lozinke se ne poklapaju'
  }
  return errors
}
