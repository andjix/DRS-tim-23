import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getFavorites } from '../api/trails'
import TrailCard from '../components/TrailCard'
import type { Favorite } from '../types/trail'

// Trails the logged-in user saved as favorites, the newest first (the route is protected in App.tsx).
export default function FavoritesPage() {
  const [favorites, setFavorites] = useState<Favorite[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let ignore = false
    getFavorites()
      .then((result) => {
        if (!ignore) {
          setFavorites(result)
        }
      })
      .catch(() => {
        if (!ignore) {
          setError('Omiljene staze ne mogu da se učitaju')
        }
      })
    return () => {
      ignore = true
    }
  }, [])

  return (
    <>
      <h2>Omiljene staze</h2>
      {error !== null && <p className="error">{error}</p>}
      {favorites === null && error === null && <p>Učitavam…</p>}
      {favorites !== null && favorites.length === 0 && (
        <p className="muted">
          Još nemate omiljenih staza. Dodajte ih sa stranice staze (<Link to="/trails">sve staze</Link>).
        </p>
      )}
      {favorites !== null && favorites.length > 0 && (
        <div className="cards">
          {favorites.map((favorite) => (
            <TrailCard key={favorite.trail.id} trail={favorite.trail} />
          ))}
        </div>
      )}
    </>
  )
}
