import type { Weather } from '../types/weather'
import { apiFetch } from './client'

// Weather on the highest point of the trail (the Engine calls Open-Meteo, never the browser).
export function getTrailWeather(trailId: number): Promise<Weather> {
  return apiFetch<Weather>(`/api/trails/${trailId}/weather`)
}
