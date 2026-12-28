import type { PublicUser } from '../types/trail'
import { apiFetch } from './client'

// Calls of the trail log routes on the Engine.

export type Weather = 'sunny' | 'cloudy' | 'rain' | 'snow' | 'fog'

export const WEATHER_LABELS: Record<Weather, string> = {
    sunny: 'Sunčano',
    cloudy: 'Oblačno',
    rain: 'Kiša',
    snow: 'Sneg',
    fog: 'Magla',
}

export type CrossingInput = {
    crossed_on: string
    duration_minutes: number
    distance_km: number
    weather: Weather
    image_path: string | null
}

export type Crossing = CrossingInput & {
    id: number
    trail_id: number
    trail_name: string
    user: PublicUser
    image_url: string | null
}

export type TrailCrossings = {
    items: Crossing[]
    fastest: Crossing | null
}

export function getCrossings(trailId: number): Promise<TrailCrossings> {
    return apiFetch<TrailCrossings>(`/api/trails/${trailId}/crossings`)
}

export function createCrossing(trailId: number, data: CrossingInput): Promise<Crossing> {
    return apiFetch<Crossing>(`/api/trails/${trailId}/crossings`, { method: 'POST', body: JSON.stringify(data) })
}

export function getMyCrossings(): Promise<Crossing[]> {
    return apiFetch<Crossing[]>('/api/users/me/crossings')
}

export function updateCrossing(id: number, data: CrossingInput): Promise<Crossing> {
    return apiFetch<Crossing>(`/api/crossings/${id}`, { method: 'PUT', body: JSON.stringify(data) })
}

export function deleteCrossing(id: number): Promise<void> {
    return apiFetch<void>(`/api/crossings/${id}`, { method: 'DELETE' })
}