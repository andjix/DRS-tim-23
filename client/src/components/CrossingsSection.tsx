import { useEffect, useState } from 'react'
import { API_URL } from '../api/client'
import { WEATHER_LABELS, createCrossing, getCrossings, type CrossingInput, type TrailCrossings } from '../api/crossings'
import { useAuth } from '../context/AuthContext'
import { formatDuration } from '../types/trail'
import CrossingForm from './CrossingForm'

// Trail log on the trail page: the record, all crossings and the form.
export default function CrossingsSection({ trailId }: { trailId: number }) {
    const { user } = useAuth()
    const [data, setData] = useState<TrailCrossings | null>(null)
    const [error, setError] = useState<string | null>(null)
    // Changed after a new entry, so the list is loaded again.
    const [version, setVersion] = useState(0)

    useEffect(() => {
        let ignore = false
        getCrossings(trailId)
            .then((result) => {
                if (!ignore) {
                    setData(result)
                    setError(null)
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
    }, [trailId, version])

    async function handleCreate(input: CrossingInput) {
        await createCrossing(trailId, input)
        setVersion((current) => current + 1)
    }

    return (
        <section>
            <h3>Dnevnik prelazaka</h3>
            {error !== null && <p className="error">{error}</p>}
            {data?.fastest && (
                <p className="badge">
                    Rekord: {formatDuration(data.fastest.duration_minutes)}, {data.fastest.user.first_name}{' '}
                    {data.fastest.user.last_name}
                </p>
            )}
            {data !== null && data.items.length === 0 && <p className="muted">Još nema zabeleženih prelazaka.</p>}
            <ul className="comments">
                {data?.items.map((crossing) => (
                    <li key={crossing.id} className="comment">
                        <strong>
                            {crossing.user.first_name} {crossing.user.last_name}
                        </strong>
                        <p>
                            {new Date(crossing.crossed_on).toLocaleDateString('sr-Latn-RS')} ·{' '}
                            {formatDuration(crossing.duration_minutes)} · {crossing.distance_km} km ·{' '}
                            {WEATHER_LABELS[crossing.weather]}
                        </p>
                        {crossing.image_url !== null && (
                            <img src={`${API_URL}${crossing.image_url}`} alt="Slika sa staze" className="comment-image" />
                        )}
                    </li>
                ))}
            </ul>
            {user !== null && (
                <>
                    <h4>Zabeleži prelazak</h4>
                    <CrossingForm submitLabel="Sačuvaj prelazak" onSubmit={handleCreate} />
                </>
            )}
        </section>
    )
}