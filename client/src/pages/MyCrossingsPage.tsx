import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { API_URL, ApiError } from '../api/client'
import {
    WEATHER_LABELS,
    deleteCrossing,
    getMyCrossings,
    updateCrossing,
    type Crossing,
    type CrossingInput,
} from '../api/crossings'
import CrossingForm from '../components/CrossingForm'
import { formatDuration } from '../types/trail'

// My trail log: view, edit and delete (the route is protected in App.tsx).
export default function MyCrossingsPage() {
    const [items, setItems] = useState<Crossing[] | null>(null)
    const [editId, setEditId] = useState<number | null>(null)
    const [error, setError] = useState<string | null>(null)
    // Changed after an edit or a delete, so the list is loaded again.
    const [version, setVersion] = useState(0)

    useEffect(() => {
        let ignore = false
        getMyCrossings()
            .then((result) => {
                if (!ignore) {
                    setItems(result)
                }
            })
            .catch(() => {
                if (!ignore) {
                    setError('Prelasci ne mogu da se učitaju')
                }
            })
        return () => {
            ignore = true
        }
    }, [version])

    async function handleUpdate(id: number, data: CrossingInput) {
        await updateCrossing(id, data)
        setEditId(null)
        setVersion((current) => current + 1)
    }

    async function handleDelete(id: number) {
        if (!window.confirm('Obrisati ovaj zapis?')) {
            return
        }
        setError(null)
        try {
            await deleteCrossing(id)
            setVersion((current) => current + 1)
        } catch (reason) {
            setError(reason instanceof ApiError ? reason.message : 'Zapis nije obrisan')
        }
    }

    return (
        <>
            <h2>Moji prelasci</h2>
            {error !== null && <p className="error">{error}</p>}
            {items === null && error === null && <p>Učitavam…</p>}
            {items !== null && items.length === 0 && <p className="muted">Još nemate zabeleženih prelazaka.</p>}
            <ul className="comments">
                {items?.map((crossing) => (
                    <li key={crossing.id} className="comment">
                        <strong>
                            <Link to={`/trails/${crossing.trail_id}`}>{crossing.trail_name}</Link>
                        </strong>
                        {editId === crossing.id ? (
                            <>
                                <CrossingForm
                                    initial={crossing}
                                    submitLabel="Sačuvaj izmene"
                                    onSubmit={(data) => handleUpdate(crossing.id, data)}
                                />
                                <button type="button" onClick={() => setEditId(null)}>
                                    Otkaži
                                </button>
                            </>
                        ) : (
                            <>
                                <p>
                                    {new Date(crossing.crossed_on).toLocaleDateString('sr-Latn-RS')} ·{' '}
                                    {formatDuration(crossing.duration_minutes)} · {crossing.distance_km} km ·{' '}
                                    {WEATHER_LABELS[crossing.weather]}
                                </p>
                                {crossing.image_url !== null && (
                                    <img src={`${API_URL}${crossing.image_url}`} alt="Slika sa staze" className="comment-image" />
                                )}
                                <div className="actions">
                                    <button type="button" onClick={() => setEditId(crossing.id)}>
                                        Izmeni
                                    </button>
                                    <button type="button" className="danger" onClick={() => void handleDelete(crossing.id)}>
                                        Obriši
                                    </button>
                                </div>
                            </>
                        )}
                    </li>
                ))}
            </ul>
        </>
    )
}