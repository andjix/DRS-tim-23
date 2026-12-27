import { useEffect, useState } from 'react'
import { getStats, type AdminStats as Stats } from '../api/admin'

// Totals shown to the admin on the dashboard.
export default function AdminStats() {
    const [stats, setStats] = useState<Stats | null>(null)
    const [error, setError] = useState(false)

    useEffect(() => {
        let ignore = false
        getStats()
            .then((result) => {
                if (!ignore) {
                    setStats(result)
                }
            })
            .catch(() => {
                if (!ignore) {
                    setError(true)
                }
            })
        return () => {
            ignore = true
        }
    }, [])

    if (error) {
        return <p className="error">Brojevi ne mogu da se učitaju</p>
    }
    if (stats === null) {
        return <p>Učitavam…</p>
    }
    return (
        <dl className="facts">
            <dt>Korisnika</dt>
            <dd>
                {stats.users} (planinara: {stats.hikers}, autora: {stats.authors})
            </dd>
            <dt>Staza</dt>
            <dd>{stats.trails}</dd>
            <dt>Zabeleženih prelazaka</dt>
            <dd>{stats.crossings}</dd>
        </dl>
    )
}