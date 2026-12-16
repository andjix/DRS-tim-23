import { useEffect, useState } from 'react'
import { getHealth, type Health } from './api/health'

const ALL_DOWN: Health = { engine: false, database: false, redis: false }

const COMPONENTS: { key: keyof Health; label: string }[] = [
  { key: 'engine', label: 'Engine (Flask)' },
  { key: 'database', label: 'Baza (MySQL)' },
  { key: 'redis', label: 'Keš (Redis)' },
]

export default function App() {
  const [health, setHealth] = useState<Health | null>(null)

  useEffect(() => {
    getHealth()
      .then(setHealth)
      .catch(() => setHealth(ALL_DOWN))
  }, [])

  return (
    <main>
      <h1>Planinarske staze</h1>
      {health === null ? (
        <p>Proveravam komponente…</p>
      ) : (
        <ul>
          {COMPONENTS.map(({ key, label }) => (
            <li key={key}>
              {label}: <strong>{health[key] ? 'radi' : 'ne radi'}</strong>
            </li>
          ))}
        </ul>
      )}
    </main>
  )
}
