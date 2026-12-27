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