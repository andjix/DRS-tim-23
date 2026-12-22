import { Link } from 'react-router-dom'
import RoleRequestButton from '../components/RoleRequestButton'
import { useAuth } from '../context/AuthContext'

// A hiker asks for the author role here; after the approval the page shows the link for a new trail.
export default function BecomeAuthorPage() {
  const { hasRole } = useAuth()

  return (
    <>
      <h2>Postani autor</h2>
      {hasRole('author') ? (
        <>
          <p role="status">Imate ulogu autora i možete da objavljujete staze.</p>
          <Link to="/trails/new" className="button">
            Nova staza
          </Link>
        </>
      ) : (
        <>
          <p>Samo autori mogu da objavljuju planinarske staze. Zahtev za ulogu autora odobrava administrator.</p>
          <RoleRequestButton />
        </>
      )}
    </>
  )
}
