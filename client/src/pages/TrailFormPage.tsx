import { useEffect, useState, type FormEvent, type ReactNode } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ApiError } from '../api/client'
import { createTrail, getTrail, updateTrail } from '../api/trails'
import ImageUpload from '../components/ImageUpload'
import {
  DIFFICULTY_LABELS,
  FLAG_LABELS,
  TRAIL_TYPE_LABELS,
  type Difficulty,
  type TrailDetail,
  type TrailFlags,
  type TrailInput,
  type TrailType,
} from '../types/trail'
import {
  EMPTY_FLAGS,
  durationMinutes,
  toNumber,
  validateTrailForm,
  type FieldErrors,
  type StepForm,
  type TrailForm,
} from '../validation/trail'

const FLAGS = Object.keys(FLAG_LABELS) as (keyof TrailFlags)[]
const TRAIL_TYPES = Object.keys(TRAIL_TYPE_LABELS) as TrailType[]
const DIFFICULTIES = Object.keys(DIFFICULTY_LABELS) as Difficulty[]

// Every step gets its own key, so React keeps the right inputs when steps move.
let nextStepKey = 1

function newStep(title = '', description = ''): StepForm {
  return { key: nextStepKey++, title, description }
}

function emptyForm(): TrailForm {
  return {
    ...EMPTY_FLAGS,
    name: '',
    mountain_range: '',
    trail_type: '',
    length_km: '',
    elevation_gain_m: '',
    highest_point_m: '',
    peak_lat: '',
    peak_lon: '',
    season: '',
    start_time_of_day: '',
    duration_hours: '',
    duration_minutes: '',
    difficulty: '',
    group_size: '',
    equipment: '',
    image_path: null,
    steps: [newStep()],
  }
}

// Existing trail -> form state (for editing).
function formFromTrail(trail: TrailDetail): TrailForm {
  const flags = Object.fromEntries(FLAGS.map((flag) => [flag, trail[flag]])) as TrailFlags
  return {
    ...flags,
    name: trail.name,
    mountain_range: trail.mountain_range,
    trail_type: trail.trail_type,
    length_km: String(trail.length_km),
    elevation_gain_m: String(trail.elevation_gain_m),
    highest_point_m: String(trail.highest_point_m),
    peak_lat: String(trail.peak_lat),
    peak_lon: String(trail.peak_lon),
    season: trail.season,
    start_time_of_day: trail.start_time_of_day,
    duration_hours: String(Math.floor(trail.estimated_duration_min / 60)),
    duration_minutes: String(trail.estimated_duration_min % 60),
    difficulty: trail.difficulty,
    group_size: trail.group_size,
    equipment: trail.equipment,
    image_path: trail.image_path,
    steps: trail.steps.map((step) => newStep(step.title, step.description)),
  }
}

// Form state -> data for the Engine (called only after validation passed).
function inputFromForm(form: TrailForm): TrailInput {
  const flags = Object.fromEntries(FLAGS.map((flag) => [flag, form[flag]])) as TrailFlags
  return {
    ...flags,
    name: form.name.trim(),
    mountain_range: form.mountain_range.trim(),
    trail_type: form.trail_type as TrailType,
    length_km: toNumber(form.length_km),
    elevation_gain_m: toNumber(form.elevation_gain_m),
    highest_point_m: toNumber(form.highest_point_m),
    peak_lat: toNumber(form.peak_lat),
    peak_lon: toNumber(form.peak_lon),
    season: form.season.trim(),
    start_time_of_day: form.start_time_of_day.trim(),
    estimated_duration_min: durationMinutes(form) ?? 0,
    difficulty: form.difficulty as Difficulty,
    group_size: form.group_size.trim(),
    equipment: form.equipment.trim(),
    image_path: form.image_path,
    steps: form.steps.map((step) => ({ title: step.title.trim(), description: step.description.trim() })),
  }
}

function Field({ label, error, children }: { label: string; error?: string; children: ReactNode }) {
  return (
    <label>
      {label}
      {children}
      {error && <span className="error">{error}</span>}
    </label>
  )
}

// One page for a new trail (/trails/new) and for editing (/trails/:id/edit).
export default function TrailFormPage() {
  const { id } = useParams()
  // key: a different trail gets a new form, so data of the edited trail does not stay in a new one.
  return <TrailFormContent key={id ?? 'new'} editId={id === undefined ? null : Number(id)} />
}

function TrailFormContent({ editId }: { editId: number | null }) {
  const navigate = useNavigate()

  const [form, setForm] = useState<TrailForm>(emptyForm)
  const [errors, setErrors] = useState<FieldErrors>({})
  const [loadError, setLoadError] = useState<string | null>(null)
  const [serverError, setServerError] = useState<string | null>(null)
  const [loading, setLoading] = useState(editId !== null)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    if (editId === null) {
      return
    }
    let ignore = false
    getTrail(editId)
      .then((trail) => {
        if (ignore) {
          return
        }
        // The Engine checks this too; here it only avoids showing a form that cannot be saved.
        if (!trail.is_owner) {
          setLoadError('Samo autor staze može da je izmeni')
        } else {
          setForm(formFromTrail(trail))
        }
      })
      .catch((reason) => {
        if (!ignore) {
          setLoadError(reason instanceof ApiError && reason.status === 404 ? 'Staza ne postoji' : 'Staza ne može da se učita')
        }
      })
      .finally(() => {
        if (!ignore) {
          setLoading(false)
        }
      })
    return () => {
      ignore = true
    }
  }, [editId])

  // Removes old messages of the changed fields; the next submit checks everything again.
  function clearErrors(isChanged: (field: string) => boolean) {
    setErrors((current) => Object.fromEntries(Object.entries(current).filter(([field]) => !isChanged(field))))
  }

  function setField<K extends keyof TrailForm>(field: K, value: TrailForm[K]) {
    setForm((current) => ({ ...current, [field]: value }))
    // Hours and minutes share one message.
    const errorField = field === 'duration_hours' || field === 'duration_minutes' ? 'estimated_duration_min' : field
    clearErrors((name) => name === errorField)
  }

  // Step messages are tied to the step number, so they are not valid after the order changes.
  function clearStepErrors() {
    clearErrors((name) => name.startsWith('steps'))
  }

  function setStep(index: number, field: 'title' | 'description', value: string) {
    setForm((current) => ({
      ...current,
      steps: current.steps.map((step, i) => (i === index ? { ...step, [field]: value } : step)),
    }))
    clearErrors((name) => name === `steps.${index}.${field}`)
  }

  function addStep() {
    setForm((current) => ({ ...current, steps: [...current.steps, newStep()] }))
  }

  function removeStep(index: number) {
    setForm((current) => ({ ...current, steps: current.steps.filter((_, i) => i !== index) }))
    clearStepErrors()
  }

  // Moves a step one place up (-1) or down (+1).
  function moveStep(index: number, direction: -1 | 1) {
    setForm((current) => {
      const steps = [...current.steps]
      const target = index + direction
      ;[steps[index], steps[target]] = [steps[target], steps[index]]
      return { ...current, steps }
    })
    clearStepErrors()
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    const found = validateTrailForm(form)
    setErrors(found)
    setServerError(null)
    if (Object.keys(found).length > 0) {
      return
    }

    setSaving(true)
    try {
      const data = inputFromForm(form)
      const trail = editId === null ? await createTrail(data) : await updateTrail(editId, data)
      navigate(`/trails/${trail.id}`)
    } catch (reason) {
      if (reason instanceof ApiError && Object.keys(reason.details).length > 0) {
        // Messages of the Engine land under the same fields (the keys are the same).
        setErrors(reason.details)
      } else {
        setServerError(reason instanceof ApiError ? reason.message : 'Staza nije sačuvana')
      }
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return <p>Učitavam stazu…</p>
  }
  if (loadError !== null) {
    return (
      <>
        <p className="error">{loadError}</p>
        <Link to="/trails">Nazad na staze</Link>
      </>
    )
  }

  const backLink = editId === null ? '/trails' : `/trails/${editId}`

  return (
    <>
      <Link to={backLink}>← Nazad</Link>
      <h2>{editId === null ? 'Nova staza' : 'Izmena staze'}</h2>

      <form className="form" onSubmit={handleSubmit} noValidate>
        <Field label="Naziv staze" error={errors.name}>
          <input value={form.name} maxLength={200} onChange={(e) => setField('name', e.target.value)} />
        </Field>
        <Field label="Planinski masiv" error={errors.mountain_range}>
          <input
            value={form.mountain_range}
            maxLength={100}
            onChange={(e) => setField('mountain_range', e.target.value)}
          />
        </Field>

        <div className="form-row">
          <Field label="Tip staze" error={errors.trail_type}>
            <select value={form.trail_type} onChange={(e) => setField('trail_type', e.target.value as TrailType)}>
              <option value="">Izaberite…</option>
              {TRAIL_TYPES.map((type) => (
                <option key={type} value={type}>
                  {TRAIL_TYPE_LABELS[type]}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Težina" error={errors.difficulty}>
            <select value={form.difficulty} onChange={(e) => setField('difficulty', e.target.value as Difficulty)}>
              <option value="">Izaberite…</option>
              {DIFFICULTIES.map((difficulty) => (
                <option key={difficulty} value={difficulty}>
                  {DIFFICULTY_LABELS[difficulty]}
                </option>
              ))}
            </select>
          </Field>
        </div>

        <div className="form-row">
          <Field label="Dužina (km)" error={errors.length_km}>
            <input inputMode="decimal" value={form.length_km} onChange={(e) => setField('length_km', e.target.value)} />
          </Field>
          <Field label="Ukupan uspon (m)" error={errors.elevation_gain_m}>
            <input
              inputMode="numeric"
              value={form.elevation_gain_m}
              onChange={(e) => setField('elevation_gain_m', e.target.value)}
            />
          </Field>
          <Field label="Najviša tačka (m)" error={errors.highest_point_m}>
            <input
              inputMode="numeric"
              value={form.highest_point_m}
              onChange={(e) => setField('highest_point_m', e.target.value)}
            />
          </Field>
        </div>

        <div className="form-row">
          <Field label="Geografska širina vrha" error={errors.peak_lat}>
            <input inputMode="decimal" value={form.peak_lat} onChange={(e) => setField('peak_lat', e.target.value)} />
          </Field>
          <Field label="Geografska dužina vrha" error={errors.peak_lon}>
            <input inputMode="decimal" value={form.peak_lon} onChange={(e) => setField('peak_lon', e.target.value)} />
          </Field>
        </div>

        <div className="form-row">
          <Field label="Procenjeno trajanje (sati)" error={errors.estimated_duration_min}>
            <input
              inputMode="numeric"
              value={form.duration_hours}
              onChange={(e) => setField('duration_hours', e.target.value)}
            />
          </Field>
          <Field label="i minuta">
            <input
              inputMode="numeric"
              value={form.duration_minutes}
              onChange={(e) => setField('duration_minutes', e.target.value)}
            />
          </Field>
        </div>

        <Field label="Preporučena sezona" error={errors.season}>
          <input value={form.season} maxLength={100} onChange={(e) => setField('season', e.target.value)} />
        </Field>
        <Field label="Preporučeno doba dana za polazak" error={errors.start_time_of_day}>
          <input
            value={form.start_time_of_day}
            maxLength={50}
            onChange={(e) => setField('start_time_of_day', e.target.value)}
          />
        </Field>
        <Field label="Preporučena veličina grupe" error={errors.group_size}>
          <input value={form.group_size} maxLength={50} onChange={(e) => setField('group_size', e.target.value)} />
        </Field>
        <Field label="Potrebna oprema" error={errors.equipment}>
          <textarea
            value={form.equipment}
            rows={3}
            maxLength={2000}
            onChange={(e) => setField('equipment', e.target.value)}
          />
        </Field>

        <fieldset>
          <legend>Oznake</legend>
          {FLAGS.map((flag) => (
            <label key={flag} className="checkbox">
              <input type="checkbox" checked={form[flag]} onChange={(e) => setField(flag, e.target.checked)} />
              {FLAG_LABELS[flag]}
            </label>
          ))}
        </fieldset>

        <ImageUpload label="Slika staze" imageUrl={form.image_path === null ? null : `/api/uploads/${form.image_path}`}
       onChange={(image) => setField('image_path', image === null ? null : image.path)} />
        {errors.image_path && <p className="error">{errors.image_path}</p>}

        <fieldset>
          <legend>Opis rute po deonicama</legend>
          {errors.steps && <p className="error">{errors.steps}</p>}
          {form.steps.map((step, index) => (
            <div key={step.key} className="step-form">
              <strong>Deonica {index + 1}</strong>
              <Field label="Naslov deonice" error={errors[`steps.${index}.title`]}>
                <input value={step.title} maxLength={150} onChange={(e) => setStep(index, 'title', e.target.value)} />
              </Field>
              <Field label="Opis" error={errors[`steps.${index}.description`]}>
                <textarea
                  value={step.description}
                  rows={2}
                  maxLength={2000}
                  onChange={(e) => setStep(index, 'description', e.target.value)}
                />
              </Field>
              <div className="actions">
                <button type="button" onClick={() => moveStep(index, -1)} disabled={index === 0}>
                  Gore
                </button>
                <button type="button" onClick={() => moveStep(index, 1)} disabled={index === form.steps.length - 1}>
                  Dole
                </button>
                <button
                  type="button"
                  className="danger"
                  onClick={() => removeStep(index)}
                  disabled={form.steps.length === 1}
                >
                  Ukloni
                </button>
              </div>
            </div>
          ))}
          <button type="button" onClick={addStep} disabled={form.steps.length >= 30}>
            Dodaj deonicu
          </button>
        </fieldset>

        {Object.keys(errors).length > 0 && <p className="error">Proverite označena polja</p>}
        {serverError !== null && <p className="error">{serverError}</p>}
        <button type="submit" disabled={saving}>
          {saving ? 'Čuvam…' : editId === null ? 'Sačuvaj stazu' : 'Sačuvaj izmene'}
        </button>
      </form>
    </>
  )
}
