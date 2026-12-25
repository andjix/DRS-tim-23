// Types that mirror to_dict() of the trail models on the Engine.

export type TrailType = 'circular' | 'one_way' | 'summit' | 'ridge' | 'river' | 'other'
export type Difficulty = 'easy' | 'medium' | 'hard'

export type TrailFlags = {
  is_marked: boolean
  has_water_source: boolean
  has_mountain_hut: boolean
  kid_friendly: boolean
  pets_allowed: boolean
}

export type PublicUser = {
  id: number
  first_name: string
  last_name: string
  role: string
  image_url: string | null
  created_at: string
}

export type TrailStep = {
  id: number
  position: number
  title: string
  description: string
}

// Short trail data (Trail.to_summary_dict), e.g. inside a favorite.
export type TrailBasic = {
  id: number
  name: string
  mountain_range: string
  trail_type: TrailType
  difficulty: Difficulty
  length_km: number
  highest_point_m: number
  estimated_duration_min: number
  image_url: string | null
  author: PublicUser
  created_at: string
}

// One card in the trail list (summary + rating).
export type TrailSummary = TrailBasic & {
  avg_rating: number | null
  ratings_count: number
}

export type TrailPage = {
  items: TrailSummary[]
  page: number
  pages: number
  total: number
}

// One trail in the list of the most popular ones; favorites decide between equal ratings.
export type PopularTrail = TrailSummary & {
  favorites_count: number
}

export type PopularTrailList = {
  items: PopularTrail[]
  // true when the Engine took the list from Redis, false when it read the database.
  cached: boolean
}

// Trail detail (Trail.to_dict + ratings, favorites and what the logged-in user did).
export type TrailDetail = TrailSummary &
  TrailFlags & {
    elevation_gain_m: number
    peak_lat: number
    peak_lon: number
    season: string
    start_time_of_day: string
    group_size: string
    equipment: string
    image_path: string | null
    steps: TrailStep[]
    updated_at: string
    favorites_count: number
    my_rating: number | null
    is_favorite: boolean
    is_owner: boolean
  }

// Data the trail form sends (POST and PUT /api/trails).
export type TrailInput = TrailFlags & {
  name: string
  mountain_range: string
  trail_type: TrailType
  length_km: number
  elevation_gain_m: number
  highest_point_m: number
  peak_lat: number
  peak_lon: number
  season: string
  start_time_of_day: string
  estimated_duration_min: number
  difficulty: Difficulty
  group_size: string
  equipment: string
  image_path: string | null
  steps: { title: string; description: string }[]
}

export type RatingSummary = {
  my_rating: number
  avg_rating: number | null
  ratings_count: number
}

export type FavoriteState = {
  is_favorite: boolean
  favorites_count: number
}

export type Favorite = {
  trail: TrailBasic
  created_at: string
}

export type TrailComment = {
  id: number
  trail_id: number
  title: string
  text: string
  image_url: string | null
  user: PublicUser
  created_at: string
}

export type CommentInput = {
  title: string
  text: string
  image_path: string | null
}

// Labels shown to the user (the Engine keeps the English codes).
export const TRAIL_TYPE_LABELS: Record<TrailType, string> = {
  circular: 'Kružna',
  one_way: 'Jednosmerna',
  summit: 'Uspon na vrh',
  ridge: 'Grebenska',
  river: 'Staza uz reku',
  other: 'Ostalo',
}

export const DIFFICULTY_LABELS: Record<Difficulty, string> = {
  easy: 'Laka',
  medium: 'Srednja',
  hard: 'Zahtevna',
}

export const FLAG_LABELS: Record<keyof TrailFlags, string> = {
  is_marked: 'Markirana staza',
  has_water_source: 'Izvor vode na stazi',
  has_mountain_hut: 'Planinarski dom na stazi',
  kid_friendly: 'Pogodno za decu',
  pets_allowed: 'Dozvoljeni kućni ljubimci',
}

// Duration is stored in minutes; it is shown as hours and minutes.
export function formatDuration(minutes: number): string {
  const hours = Math.floor(minutes / 60)
  const rest = minutes % 60
  if (hours === 0) {
    return `${rest} min`
  }
  return rest === 0 ? `${hours} h` : `${hours} h ${rest} min`
}
