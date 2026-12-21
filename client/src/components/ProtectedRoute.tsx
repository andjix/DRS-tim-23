import { Link, Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import type { Role } from '../types/user'

type Props = {
  // Roles that may open the pages; without it every logged-in user may.
  roles?: Role[]
}

// Wraps routes in App.tsx: opens them only for a logged-in user with the right role.
// This only hides the pages; the real check is on the Engine (login_required, role_required).
export default function ProtectedRoute({ roles }: Props) {
  const { user, hasRole } = useAuth()
  const location = useLocation()

  if (user === null) {
    // LoginPage reads "from" and returns the user to this page after the login.
    return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />
  }
  if (roles !== undefined && !hasRole(...roles)) {
    return (
      <>
        <p className="error">Nemate pravo pristupa ovoj stranici</p>
        <Link to="/trails">Nazad na staze</Link>
      </>
    )
  }
  return <Outlet />
}
