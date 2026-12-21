import { Link } from 'react-router-dom'
import { API_URL } from '../api/client'
import { DIFFICULTY_LABELS, formatDuration, type TrailBasic } from '../types/trail'
import StarRating from './StarRating'

type Props = {
  // The rating is shown only when it is given (the trail list has it, favorites do not).
  trail: TrailBasic & { avg_rating?: number | null; ratings_count?: number }
}

// One trail as a card that opens the trail page; used in the list and in favorites.
export default function TrailCard({ trail }: Props) {
  return (
    <Link to={`/trails/${trail.id}`} className="card">
      {trail.image_url !== null && <img src={`${API_URL}${trail.image_url}`} alt={trail.name} className="card-image" />}
      <h3>{trail.name}</h3>
      <p className="muted">
        {trail.mountain_range} · {DIFFICULTY_LABELS[trail.difficulty]}
      </p>
      <p>
        {trail.length_km} km · {trail.highest_point_m} m · {formatDuration(trail.estimated_duration_min)}
      </p>
      {trail.avg_rating !== undefined && (
        <p>
          <StarRating value={trail.avg_rating} />{' '}
          {trail.avg_rating === null ? 'bez ocene' : `${trail.avg_rating} (${trail.ratings_count})`}
        </p>
      )}
      <small className="muted">
        Autor: {trail.author.first_name} {trail.author.last_name}
      </small>
    </Link>
  )
}
