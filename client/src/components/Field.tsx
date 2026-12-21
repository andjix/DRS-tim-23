import type { ReactNode } from 'react'

type Props = {
  label: string
  error?: string
  children: ReactNode
}

// One form field: label, input (children) and the error message below it.
export default function Field({ label, error, children }: Props) {
  return (
    <label>
      {label}
      {children}
      {error && <span className="error">{error}</span>}
    </label>
  )
}
