import type {
  CommentInput,
  Favorite,
  FavoriteState,
  PopularTrailList,
  RatingSummary,
  TrailComment,
  TrailDetail,
  TrailInput,
  TrailPage,
} from '../types/trail'
import { apiFetch } from './client'

// Calls of the trail routes on the Engine (/api/trails...).

export function getTrails(page: number): Promise<TrailPage> {
  return apiFetch<TrailPage>(`/api/trails?page=${page}`)
}

export function getPopularTrails(): Promise<PopularTrailList> {
  return apiFetch<PopularTrailList>('/api/trails/popular')
}

export function getTrail(id: number): Promise<TrailDetail> {
  return apiFetch<TrailDetail>(`/api/trails/${id}`)
}

export function createTrail(data: TrailInput): Promise<TrailDetail> {
  return apiFetch<TrailDetail>('/api/trails', { method: 'POST', body: JSON.stringify(data) })
}

export function updateTrail(id: number, data: TrailInput): Promise<TrailDetail> {
  return apiFetch<TrailDetail>(`/api/trails/${id}`, { method: 'PUT', body: JSON.stringify(data) })
}

export function deleteTrail(id: number): Promise<void> {
  return apiFetch<void>(`/api/trails/${id}`, { method: 'DELETE' })
}

export function rateTrail(id: number, value: number): Promise<RatingSummary> {
  return apiFetch<RatingSummary>(`/api/trails/${id}/rating`, {
    method: 'PUT',
    body: JSON.stringify({ value }),
  })
}

export function addFavorite(id: number): Promise<FavoriteState> {
  return apiFetch<FavoriteState>(`/api/trails/${id}/favorite`, { method: 'POST' })
}

export function removeFavorite(id: number): Promise<FavoriteState> {
  return apiFetch<FavoriteState>(`/api/trails/${id}/favorite`, { method: 'DELETE' })
}

export function getFavorites(): Promise<Favorite[]> {
  return apiFetch<Favorite[]>('/api/users/me/favorites')
}

export function getComments(trailId: number): Promise<TrailComment[]> {
  return apiFetch<TrailComment[]>(`/api/trails/${trailId}/comments`)
}

export function createComment(trailId: number, data: CommentInput): Promise<TrailComment> {
  return apiFetch<TrailComment>(`/api/trails/${trailId}/comments`, {
    method: 'POST',
    body: JSON.stringify(data),
  })
}
