import type { CommentInput } from '../types/trail'

// Same rules as on the Engine (validation/trail_validators.py, PLAN_RADA.md 2.11).
// Every function returns {field: message}; an empty object means the data is valid.

export type FieldErrors = Record<string, string>

export const REQUIRED = 'Polje je obavezno'

export function checkText(errors: FieldErrors, field: string, value: string, maxLength: number): void {
  if (value.trim() === '') {
    errors[field] = REQUIRED
  } else if (value.trim().length > maxLength) {
    errors[field] = `Najviše ${maxLength} karaktera`
  }
}

export function validateComment(data: CommentInput): FieldErrors {
  const errors: FieldErrors = {}
  checkText(errors, 'title', data.title, 150)
  checkText(errors, 'text', data.text, 2000)
  return errors
}
