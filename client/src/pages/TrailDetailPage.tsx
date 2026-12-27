import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { API_URL, ApiError } from '../api/client'
import { addFavorite, deleteTrail, getComments, getTrail, rateTrail, removeFavorite } from '../api/trails'
import CommentForm from '../components/CommentForm'
import CommentList from '../components/CommentList'
import StarRating from '../components/StarRating'
import WeatherPanel from '../components/WeatherPanel'
import { useAuth } from '../context/AuthContext'
import CrossingsSection from '../components/CrossingsSection'
import FollowButton from '../components/FollowButton'

import {
  DIFFICULTY_LABELS,
  FLAG_LABELS,
  TRAIL_TYPE_LABELS,
  formatDuration,
  type TrailComment,
  type TrailDetail,
  type TrailFlags,
} from '../types/trail'

const FLAGS = Object.keys(FLAG_LABELS) as (keyof TrailFlags)[]

// Trail page: all data, steps, rating, favorites and comments.
export default function TrailDetailPage() {
  const trailId = Number(useParams().id)
  const navigate = useNavigate()
  const { user } = useAuth()
  const loggedIn = user !== null

  const [trail, setTrail] = useState<TrailDetail | null>(null)
  const [comments, setComments] = useState<TrailComment[]>([])
  const [error, setError] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    let ignore = false
    // The trail and the comments are loaded separately: an error in one does not hide the other.
    getTrail(trailId)
      .then((result) => {
        if (!ignore) {
          setTrail(result)
          setError(null)
        }
      })
      .catch((reason) => {
        if (!ignore) {
          setError(reason instanceof ApiError && reason.status === 404 ? 'Staza ne postoji' : 'Staza ne može da se učita')
        }
      })
    getComments(trailId)
      .then((result) => {
        if (!ignore) {
          setComments(result)
        }
      })
      .catch(() => undefined)
    return () => {
      ignore = true
    }
    // is_owner, my_rating and is_favorite depend on the user, so a login or logout loads the trail again.
  }, [trailId, loggedIn])

  // Runs one action (rate, favorite, delete) and shows the server message if it fails.
  async function runAction(action: () => Promise<void>) {
    setBusy(true)
    setActionError(null)
    try {
      await action()
    } catch (reason) {
      setActionError(reason instanceof ApiError ? reason.message : 'Akcija nije uspela')
    } finally {
      setBusy(false)
    }
  }

  function handleRate(value: number) {
    void runAction(async () => {
      const result = await rateTrail(trailId, value)
      setTrail((current) => (current === null ? current : { ...current, ...result }))
    })
  }

  function handleFavorite() {
    if (trail === null) {
      return
    }
    void runAction(async () => {
      const result = trail.is_favorite ? await removeFavorite(trailId) : await addFavorite(trailId)
      setTrail((current) => (current === null ? current : { ...current, ...result }))
    })
  }

  function handleDelete() {
    if (!window.confirm('Da li sigurno želite da obrišete ovu stazu?')) {
      return
    }
    void runAction(async () => {
      await deleteTrail(trailId)
      navigate('/trails')
    })
  }

  if (error !== null) {
    return (
      <>
        <p className="error">{error}</p>
        <Link to="/trails">Nazad na staze</Link>
      </>
    )
  }
  if (trail === null) {
    return <p>Učitavam stazu…</p>
  }

  return (
    <article className="trail-detail">
      <Link to="/trails">← Sve staze</Link>
      <h2>{trail.name}</h2>
      <p className="muted">
        {trail.mountain_range} · Autor:{' '}
        <Link to={`/authors/${trail.author.id}`}>
          {trail.author.first_name} {trail.author.last_name}
        </Link>
      </p>

      {trail.is_owner && (
        <div className="actions">
          <Link to={`/trails/${trail.id}/edit`} className="button">
            Izmeni
          </Link>
          <button type="button" className="danger" onClick={handleDelete} disabled={busy}>
            Obriši
          </button>
        </div>
      )}

      {trail.image_url !== null && (
        <img src={`${API_URL}${trail.image_url}`} alt={trail.name} className="trail-image" />
      )}

      <dl className="facts">
        <dt>Tip staze</dt>
        <dd>{TRAIL_TYPE_LABELS[trail.trail_type]}</dd>
        <dt>Težina</dt>
        <dd>{DIFFICULTY_LABELS[trail.difficulty]}</dd>
        <dt>Dužina</dt>
        <dd>{trail.length_km} km</dd>
        <dt>Ukupan uspon</dt>
        <dd>{trail.elevation_gain_m} m</dd>
        <dt>Najviša tačka</dt>
        <dd>
          {trail.highest_point_m} m ({trail.peak_lat}, {trail.peak_lon})
        </dd>
        <dt>Procenjeno trajanje</dt>
        <dd>{formatDuration(trail.estimated_duration_min)}</dd>
        <dt>Preporučena sezona</dt>
        <dd>{trail.season}</dd>
        <dt>Doba dana za polazak</dt>
        <dd>{trail.start_time_of_day}</dd>
        <dt>Veličina grupe</dt>
        <dd>{trail.group_size}</dd>
        <dt>Potrebna oprema</dt>
        <dd>{trail.equipment}</dd>
      </dl>

      <div className="badges">
        {FLAGS.filter((flag) => trail[flag]).map((flag) => (
          <span key={flag} className="badge">
            {FLAG_LABELS[flag]}
          </span>
        ))}
      </div>

      <section>
        <h3>Ocena</h3>
        <p>
          <StarRating value={trail.avg_rating} />{' '}
          {trail.avg_rating === null ? 'Staza još nije ocenjena' : `${trail.avg_rating} (${trail.ratings_count} ocena)`}
        </p>
        {loggedIn && !trail.is_owner && (
          <p>
            Vaša ocena: <StarRating value={trail.my_rating} onRate={handleRate} disabled={busy} />
          </p>
        )}
        <p>
          U omiljenim kod {trail.favorites_count} korisnika{' '}
          {loggedIn && (
            <button type="button" onClick={handleFavorite} disabled={busy}>
              {trail.is_favorite ? 'Ukloni iz omiljenih' : 'Dodaj u omiljene'}
            </button>
          )}
        </p>
        {actionError !== null && <p className="error">{actionError}</p>}
      </section>

          <WeatherPanel trailId={trail.id} />
          <FollowButton trailId={trail.id} />
          <CrossingsSection trailId={trail.id} />

      <section>
        <h3>Opis rute po deonicama</h3>
        <ol className="steps">
          {trail.steps.map((step) => (
            <li key={step.id}>
              <strong>{step.title}</strong>
              <p>{step.description}</p>
            </li>
          ))}
        </ol>
      </section>

      <section>
        <h3>Komentari</h3>
        {loggedIn && (
          <CommentForm trailId={trail.id} onCreated={(comment) => setComments((current) => [comment, ...current])} />
        )}
        <CommentList comments={comments} />
      </section>
    </article>
  )
}
