const API_URL = import.meta.env.VITE_API_URL

export type Health = {
  engine: boolean
  database: boolean
  redis: boolean
}

export async function getHealth(): Promise<Health> {
  // 503 je očekivan odgovor kad baza ili Redis ne rade, pa i tada čitamo telo.
  const response = await fetch(`${API_URL}/api/health`)
  if (response.status !== 200 && response.status !== 503) {
    throw new Error(`Neočekivan odgovor: ${response.status}`)
  }
  return response.json()
}
