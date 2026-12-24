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
