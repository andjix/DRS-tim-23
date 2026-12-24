import type { PublicUser, TrailSummary } from './trail'

export type TopAuthor = {
  id: number
  first_name: string
  last_name: string
  avg_rating: number
  ratings_count: number
}

export type TopAuthorList = {
  items: TopAuthor[]
  // true when the Engine took the list from Redis, false when it read the database.
  cached: boolean
}

// Author page (AuthorService.author_profile on the Engine).
export type AuthorProfile = PublicUser & {
  trails_count: number
  // null when nobody has rated the author's trails yet.
  avg_rating: number | null
  ratings_count: number
  trails: TrailSummary[]
}
