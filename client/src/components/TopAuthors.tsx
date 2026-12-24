import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getTopAuthors } from '../api/authors'
import type { TopAuthorList } from '../types/author'
import StarRating from './StarRating'

// Five best authors by average rating. It loads on its own, so an error here does not affect the page.
export default function TopAuthors() {
  const [data, setData] = useState<TopAuthorList | null>(null)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    let ignore = false
    getTopAuthors()
      .then((result) => {
        if (!ignore) {
          setData(result)
        }
      })
      .catch(() => {
        if (!ignore) {
          setFailed(true)
        }
      })
    return () => {
      ignore = true
    }
  }, [])

  return (
    <section>
      <h3>Najbolje ocenjeni autori</h3>
      {failed && <p className="error">Lista autora ne može da se učita</p>}
      {!failed && data === null && <p>Učitavam…</p>}
      {data !== null && data.items.length === 0 && <p className="muted">Još nema ocenjenih autora.</p>}
      {data !== null && data.items.length > 0 && (
        <>
          <table className="table">
            <thead>
              <tr>
                <th>Mesto</th>
                <th>Autor</th>
                <th>Prosečna ocena</th>
                <th>Broj ocena</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((author, index) => (
                <tr key={author.id}>
                  <td>{index + 1}.</td>
                  <td>
                    <Link to={`/authors/${author.id}`}>
                      {author.first_name} {author.last_name}
                    </Link>
                  </td>
                  <td>
                    <StarRating value={author.avg_rating} /> {author.avg_rating.toFixed(2)}
                  </td>
                  <td>{author.ratings_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="muted">Izvor: {data.cached ? 'keš' : 'baza'}</p>
        </>
      )}
    </section>
  )
}
