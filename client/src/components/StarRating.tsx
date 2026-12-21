import { useState } from 'react'

type Props = {
  value: number | null
  // Without onRate the stars are only shown (not clickable).
  onRate?: (value: number) => void
  disabled?: boolean
}

const STARS = [1, 2, 3, 4, 5]

// Five stars: shows a rating and, if onRate is given, lets the user rate from 1 to 5.
export default function StarRating({ value, onRate, disabled = false }: Props) {
  const [hovered, setHovered] = useState<number | null>(null)
  const shown = hovered ?? value ?? 0

  if (onRate === undefined) {
    return (
      <span className="stars" aria-label={value === null ? 'Bez ocene' : `Ocena ${value}`}>
        {STARS.map((star) => (
          <span key={star} className={star <= Math.round(shown) ? 'star filled' : 'star'}>
            ★
          </span>
        ))}
      </span>
    )
  }

  return (
    <span className="stars" onMouseLeave={() => setHovered(null)}>
      {STARS.map((star) => (
        <button
          key={star}
          type="button"
          className={star <= shown ? 'star filled' : 'star'}
          disabled={disabled}
          onMouseEnter={() => setHovered(star)}
          onClick={() => onRate(star)}
          aria-label={`Oceni sa ${star}`}
        >
          ★
        </button>
      ))}
    </span>
  )
}
