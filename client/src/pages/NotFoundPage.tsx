import { Link } from 'react-router-dom'

export default function NotFoundPage() {
  return (
    <>
      <p>Stranica ne postoji.</p>
      <Link to="/">Nazad na početnu</Link>
    </>
  )
}
