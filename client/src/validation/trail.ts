import { FLAG_LABELS, type CommentInput, type Difficulty, type TrailFlags, type TrailType } from '../types/trail'

// Same rules as on the Engine (validation/trail_validators.py, PLAN_RADA.md 2.11).
// Every function returns {field: message}; an empty object means the data is valid.

export type FieldErrors = Record<string, string>

export const REQUIRED = 'Polje je obavezno'

const LONG_TEXT_MAX_LENGTH = 2000
const STEPS_MIN = 1
const STEPS_MAX = 30
const DURATION_MIN = 1
const DURATION_MAX = 2880

export function checkText(errors: FieldErrors, field: string, value: string, maxLength: number): void {
  if (value.trim() === '') {
    errors[field] = REQUIRED
  } else if (value.trim().length > maxLength) {
    errors[field] = `Najviše ${maxLength} karaktera`
  }
}

// Number fields are kept as text in the form; this checks the text and the range.
export function checkNumber(
  errors: FieldErrors,
  field: string,
  value: string,
  min: number,
  max: number,
  integer = false,
): void {
  if (value.trim() === '') {
    errors[field] = REQUIRED
    return
  }
  const number = Number(value.replace(',', '.'))
  if (!Number.isFinite(number)) {
    errors[field] = 'Vrednost mora biti broj'
  } else if (integer && !Number.isInteger(number)) {
    errors[field] = 'Vrednost mora biti ceo broj'
  } else if (number < min || number > max) {
    errors[field] = `Vrednost mora biti između ${min} i ${max}`
  }
}

export function toNumber(value: string): number {
  return Number(value.replace(',', '.'))
}

export function validateComment(data: CommentInput): FieldErrors {
  const errors: FieldErrors = {}
  checkText(errors, 'title', data.title, 150)
  checkText(errors, 'text', data.text, LONG_TEXT_MAX_LENGTH)
  return errors
}

// State of the trail form: numbers as text, duration as hours and minutes.
export type StepForm = { key: number; title: string; description: string }

export type TrailForm = TrailFlags & {
  name: string
  mountain_range: string
  trail_type: TrailType | ''
  length_km: string
  elevation_gain_m: string
  highest_point_m: string
  peak_lat: string
  peak_lon: string
  season: string
  start_time_of_day: string
  duration_hours: string
  duration_minutes: string
  difficulty: Difficulty | ''
  group_size: string
  equipment: string
  image_path: string | null
  steps: StepForm[]
}

export const EMPTY_FLAGS = Object.fromEntries(Object.keys(FLAG_LABELS).map((flag) => [flag, false])) as TrailFlags

// Total duration in minutes, or null when hours/minutes are not whole numbers.
export function durationMinutes(form: TrailForm): number | null {
  const hours = form.duration_hours.trim() === '' ? 0 : Number(form.duration_hours)
  const minutes = form.duration_minutes.trim() === '' ? 0 : Number(form.duration_minutes)
  if (!Number.isInteger(hours) || !Number.isInteger(minutes) || hours < 0 || minutes < 0 || minutes > 59) {
    return null
  }
  return hours * 60 + minutes
}

// Error keys are the same as the Engine's (steps.0.title ...), so messages land under the right field.
export function validateTrailForm(form: TrailForm): FieldErrors {
  const errors: FieldErrors = {}
  checkText(errors, 'name', form.name, 200)
  checkText(errors, 'mountain_range', form.mountain_range, 100)
  if (form.trail_type === '') {
    errors.trail_type = REQUIRED
  }
  checkNumber(errors, 'length_km', form.length_km, 0.1, 200)
  checkNumber(errors, 'elevation_gain_m', form.elevation_gain_m, 0, 9000, true)
  checkNumber(errors, 'highest_point_m', form.highest_point_m, 0, 8849, true)
  checkNumber(errors, 'peak_lat', form.peak_lat, -90, 90)
  checkNumber(errors, 'peak_lon', form.peak_lon, -180, 180)
  checkText(errors, 'season', form.season, 100)
  checkText(errors, 'start_time_of_day', form.start_time_of_day, 50)

  const duration = durationMinutes(form)
  if (form.duration_hours.trim() === '' && form.duration_minutes.trim() === '') {
    errors.estimated_duration_min = REQUIRED
  } else if (duration === null) {
    errors.estimated_duration_min = 'Sati i minuti moraju biti celi brojevi (minuti od 0 do 59)'
  } else if (duration < DURATION_MIN || duration > DURATION_MAX) {
    errors.estimated_duration_min = 'Trajanje mora biti između 1 minuta i 48 sati'
  }

  if (form.difficulty === '') {
    errors.difficulty = REQUIRED
  }
  checkText(errors, 'group_size', form.group_size, 50)
  checkText(errors, 'equipment', form.equipment, LONG_TEXT_MAX_LENGTH)

  if (form.steps.length < STEPS_MIN) {
    errors.steps = `Unesite bar ${STEPS_MIN} deonicu`
  } else if (form.steps.length > STEPS_MAX) {
    errors.steps = `Najviše ${STEPS_MAX} deonica`
  }
  form.steps.forEach((step, index) => {
    checkText(errors, `steps.${index}.title`, step.title, 150)
    checkText(errors, `steps.${index}.description`, step.description, LONG_TEXT_MAX_LENGTH)
  })
  return errors
}
