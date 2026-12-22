import { useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

// Navigation shared by all pages; the links depend on who is logged in and on the role.
export default function Navbar() {
  const { user, logout, hasRole } = useAuth()
  const navigate = useNavigate()
  const [leaving, setLeaving] = useState(false)

  async function handleLogout() {
    setLeaving(true)
    // Leave a protected page first; otherwise ProtectedRoute would remember it for the next user.
    navigate('/trails')
    await logout()
    setLeaving(false)
    navigate('/login', { replace: true })
  }

  return (
    <header>
      <Link to="/">
        <h1>Planinarske staze</h1>
      </Link>
      <nav>
        <NavLink to="/trails" end>
          Staze
        </NavLink>
        {hasRole('author') && <NavLink to="/trails/new">Nova staza</NavLink>}
        {hasRole('hiker') && <NavLink to="/become-author">Postani autor</NavLink>}
        {hasRole('admin') && <NavLink to="/admin/role-requests">Zahtevi</NavLink>}
        {/* TODO (Rodić): admin link to the users page with hasRole('admin'). */}
        {user === null ? (
          <>
            <NavLink to="/login">Prijava</NavLink>
            <NavLink to="/register">Registracija</NavLink>
          </>
        ) : (
          <>
            <NavLink to="/favorites">Omiljene</NavLink>
            {/* TODO (Jeftić): <NotificationBell />. */}
            {/* TODO (Rodić): turn the name into a link to the profile page. */}
            <span className="muted">
              {user.first_name} {user.last_name}
            </span>
            <button type="button" onClick={handleLogout} disabled={leaving}>
              Odjavi se
            </button>
          </>
        )}
      </nav>
    </header>
  )
}
