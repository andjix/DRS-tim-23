import { useEffect, useState } from 'react'
import { getTrailWeather } from '../api/weather'
import { SOURCE_LABELS, weatherLabel, type Weather } from '../types/weather'

type WeatherPanelProps = {
  trailId: number
}

// A value can be missing in the Open-Meteo answer.
function withUnit(value: number | null, unit: string): string {
  return value === null ? 'nema podatka' : `${value} ${unit}`
}

function formatDay(date: string): string {
  // With "T00:00" the date is read as local time, not as UTC.
  return new Date(`${date}T00:00`).toLocaleDateString('sr-Latn-RS', {
    weekday: 'long',
    day: 'numeric',
    month: 'numeric',
  })
}

function formatTime(time: string): string {
  return new Date(time).toLocaleString('sr-Latn-RS', {
    day: 'numeric',
    month: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

// Weather on the peak. It loads on its own, so an error here does not affect the trail page.
export default function WeatherPanel({ trailId }: WeatherPanelProps) {
  const [weather, setWeather] = useState<Weather | null>(null)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    let ignore = false
    getTrailWeather(trailId)
      .then((result) => {
        if (!ignore) {
          setWeather(result)
          setFailed(false)
        }
      })
      .catch(() => {
        if (!ignore) {
          setFailed(true)
        }
      })
    return () => {
      ignore = true
    }
  }, [trailId])

  return (
    <section>
      <h3>Uslovi na vrhu</h3>
      {failed && <p className="muted">Prognoza trenutno nije dostupna</p>}
      {!failed && weather === null && <p className="muted">Učitavam prognozu…</p>}
      {!failed && weather !== null && <WeatherContent weather={weather} />}
    </section>
  )
}

function WeatherContent({ weather }: { weather: Weather }) {
  if (!weather.available) {
    return <p className="muted">{weather.message}</p>
  }

  const { current, days } = weather
  return (
    <>
      {weather.stale && <p className="warning">{weather.message}</p>}

      <p>
        <strong>{weatherLabel(current.weather_code)}</strong>
      </p>
      <dl className="facts">
        <dt>Temperatura</dt>
        <dd>{withUnit(current.temperature_c, '°C')}</dd>
        <dt>Vetar</dt>
        <dd>{withUnit(current.wind_kmh, 'km/h')}</dd>
        <dt>Padavine</dt>
        <dd>{withUnit(current.precipitation_mm, 'mm')}</dd>
        <dt>Vidljivost</dt>
        <dd>{withUnit(current.visibility_km, 'km')}</dd>
      </dl>

      <h4>Naredna tri dana</h4>
      <div className="cards">
        {days.map((day) => (
          <div key={day.date} className="weather-day">
            <strong>{formatDay(day.date)}</strong>
            <p>{weatherLabel(day.weather_code)}</p>
            <p>Najviša: {withUnit(day.temperature_max_c, '°C')}</p>
            <p>Najniža: {withUnit(day.temperature_min_c, '°C')}</p>
            <p>Padavine: {withUnit(day.precipitation_mm, 'mm')}</p>
            <p>Vetar do: {withUnit(day.wind_max_kmh, 'km/h')}</p>
          </div>
        ))}
      </div>
      <p className="muted">
        Podaci od {formatTime(current.time)} · izvor: {SOURCE_LABELS[weather.source]}
      </p>
    </>
  )
}
