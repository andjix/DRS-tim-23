import { useState } from 'react'
import { ApiError } from '../api/client'
import { createReport } from '../api/reports'

// Local date as YYYY-MM-DD, for the file name.
function dateText(date: Date): string {
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${date.getFullYear()}-${month}-${day}`
}

// The browser saves a file only through a link, so a temporary one is clicked from the code.
function saveFile(file: Blob, name: string): void {
  const url = URL.createObjectURL(file)
  const link = document.createElement('a')
  link.href = url
  link.download = name
  link.click()
  // Frees the memory, after the browser has had time to start the download.
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

// Button for the administrator: asks the Engine for the PDF report and downloads it.
export default function ReportButton() {
  const [creating, setCreating] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleClick() {
    setCreating(true)
    setError(null)
    try {
      saveFile(await createReport(), `izvestaj-${dateText(new Date())}.pdf`)
    } catch (reason) {
      setError(
        reason instanceof ApiError ? reason.message : 'Izveštaj nije preuzet, pokušajte ponovo',
      )
    } finally {
      setCreating(false)
    }
  }

  return (
    <section>
      <h3>Izveštaj</h3>
      <button type="button" onClick={handleClick} disabled={creating}>
        {creating ? 'Pravim izveštaj…' : 'Preuzmi PDF izveštaj'}
      </button>
      {error !== null && <p className="error">{error}</p>}
    </section>
  )
}
