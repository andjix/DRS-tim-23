// Types that mirror WeatherService.get_forecast() on the Engine.

export type CurrentWeather = {
  time: string
  temperature_c: number | null
  wind_kmh: number | null
  precipitation_mm: number | null
  visibility_km: number | null
  weather_code: number | null
}

export type WeatherDay = {
  date: string
  temperature_max_c: number | null
  temperature_min_c: number | null
  precipitation_mm: number | null
  wind_max_kmh: number | null
  weather_code: number | null
}

export type WeatherSource = 'live' | 'cache' | 'backup'

// "available" tells which of the two answers came, so TypeScript knows which fields exist.
export type Weather =
  | {
      available: true
      source: WeatherSource
      stale: boolean
      message?: string
      current: CurrentWeather
      days: WeatherDay[]
    }
  | { available: false; message: string }

export const SOURCE_LABELS: Record<WeatherSource, string> = {
  live: 'Open-Meteo',
  cache: 'keš',
  backup: 'rezervna kopija',
}

// WMO weather codes that Open-Meteo returns.
const WEATHER_LABELS: Record<number, string> = {
  0: 'Vedro',
  1: 'Pretežno vedro',
  2: 'Delimično oblačno',
  3: 'Oblačno',
  45: 'Magla',
  48: 'Magla sa injem',
  51: 'Slaba rosulja',
  53: 'Rosulja',
  55: 'Jaka rosulja',
  56: 'Slaba ledena rosulja',
  57: 'Ledena rosulja',
  61: 'Slaba kiša',
  63: 'Kiša',
  65: 'Jaka kiša',
  66: 'Slaba ledena kiša',
  67: 'Ledena kiša',
  71: 'Slab sneg',
  73: 'Sneg',
  75: 'Jak sneg',
  77: 'Snežna zrna',
  80: 'Slabi pljuskovi',
  81: 'Pljuskovi',
  82: 'Jaki pljuskovi',
  85: 'Slabi snežni pljuskovi',
  86: 'Jaki snežni pljuskovi',
  95: 'Grmljavina',
  96: 'Grmljavina sa gradom',
  99: 'Grmljavina sa jakim gradom',
}

export function weatherLabel(code: number | null): string {
  return (code !== null && WEATHER_LABELS[code]) || 'Nepoznato'
}
