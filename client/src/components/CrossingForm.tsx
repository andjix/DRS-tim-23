import { useState, type FormEvent } from 'react'
import { ApiError } from '../api/client'
import { WEATHER_LABELS, type Crossing, type CrossingInput, type Weather } from '../api/crossings'
import { REQUIRED, checkNumber, toNumber, type FieldErrors } from '../validation/trail'
import { todayText } from '../validation/user'
import Field from './Field'
import ImageUpload from './ImageUpload'

const WEATHERS = Object.keys(WEATHER_LABELS) as Weather[]

type Props = {
    // Existing entry when editing; without it the form is empty.
    initial?: Crossing
    submitLabel: string
    onSubmit: (data: CrossingInput) => Promise<void>
}

function emptyForm(initial?: Crossing) {
    return {
        crossed_on: initial?.crossed_on ?? '',
        hours: initial ? String(Math.floor(initial.duration_minutes / 60)) : '',
        minutes: initial ? String(initial.duration_minutes % 60) : '',
        distance_km: initial ? String(initial.distance_km) : '',
        weather: (initial?.weather ?? '') as Weather | '',
        image_path: initial?.image_path ?? null,
    }
}

export default function CrossingForm({ initial, submitLabel, onSubmit }: Props) {
    const [form, setForm] = useState(() => emptyForm(initial))
    const [errors, setErrors] = useState<FieldErrors>({})
    const [serverError, setServerError] = useState<string | null>(null)
    const [saving, setSaving] = useState(false)

    function setField(field: keyof ReturnType<typeof emptyForm>, value: string | null) {
        setForm((current) => ({ ...current, [field]: value }))
    }

    async function handleSubmit(event: FormEvent) {
        event.preventDefault()
        const found: FieldErrors = {}
        if (form.crossed_on === '') {
            found.crossed_on = REQUIRED
        } else if (form.crossed_on > todayText()) {
            found.crossed_on = 'Datum ne sme biti u budućnosti'
        }
        const hours = Number(form.hours || 0)
        const minutes = Number(form.minutes || 0)
        const total = hours * 60 + minutes
        if (!Number.isInteger(hours) || !Number.isInteger(minutes) || hours < 0 || minutes < 0 || minutes > 59) {
            found.duration_minutes = 'Sati i minuti moraju biti celi brojevi (minuti od 0 do 59)'
        } else if (total < 1 || total > 2880) {
            found.duration_minutes = 'Vreme mora biti između 1 minuta i 48 sati'
        }
        checkNumber(found, 'distance_km', form.distance_km, 0.1, 200)
        if (form.weather === '') {
            found.weather = REQUIRED
        }
        setErrors(found)
        setServerError(null)
        if (Object.keys(found).length > 0) {
            return
        }

        setSaving(true)
        try {
            await onSubmit({
                crossed_on: form.crossed_on,
                duration_minutes: total,
                distance_km: toNumber(form.distance_km),
                weather: form.weather as Weather,
                image_path: form.image_path,
            })
            if (initial === undefined) {
                setForm(emptyForm())
            }
        } catch (error) {
            if (error instanceof ApiError) {
                setErrors(error.details)
                setServerError(error.message)
            } else {
                setServerError('Zapis nije sačuvan')
            }
        } finally {
            setSaving(false)
        }
    }

    return (
        <form className="form" onSubmit={handleSubmit} noValidate>
            <Field label="Datum prelaska" error={errors.crossed_on}>
                <input type="date" value={form.crossed_on} max={todayText()} onChange={(e) => setField('crossed_on', e.target.value)} />
            </Field>
            <div className="form-row">
                <Field label="Sati" error={errors.duration_minutes}>
                    <input inputMode="numeric" value={form.hours} onChange={(e) => setField('hours', e.target.value)} />
                </Field>
                <Field label="Minuti">
                    <input inputMode="numeric" value={form.minutes} onChange={(e) => setField('minutes', e.target.value)} />
                </Field>
            </div>
            <Field label="Pređena distanca (km)" error={errors.distance_km}>
                <input inputMode="decimal" value={form.distance_km} onChange={(e) => setField('distance_km', e.target.value)} />
            </Field>
            <Field label="Vremenski uslovi" error={errors.weather}>
                <select value={form.weather} onChange={(e) => setField('weather', e.target.value)}>
                    <option value="">Izaberite…</option>
                    {WEATHERS.map((weather) => (
                        <option key={weather} value={weather}>
                            {WEATHER_LABELS[weather]}
                        </option>
                    ))}
                </select>
            </Field>
            <ImageUpload
                label="Slika sa staze (opciono)"
                imageUrl={form.image_path === null ? null : `/api/uploads/${form.image_path}`}
                onChange={(image) => setField('image_path', image === null ? null : image.path)}
            />
            {serverError !== null && <p className="error">{serverError}</p>}
            <button type="submit" disabled={saving}>
                {saving ? 'Čuvam…' : submitLabel}
            </button>
        </form>
    )
}