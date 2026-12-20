import { API_URL } from './client'

export type Health = {
  engine: boolean
  database: boolean
  redis: boolean
}

export async function getHealth(): Promise<Health> {
  // 503 is an expected answer when the database or Redis is down, so the body is read then too.
  const response = await fetch(`${API_URL}/api/health`)
  if (response.status !== 200 && response.status !== 503) {
    throw new Error(`Neočekivan odgovor: ${response.status}`)
  }
  return response.json()
}
