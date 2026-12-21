import { Link, Outlet } from 'react-router-dom'

// Common frame for all pages: header with navigation, page content below.
export default function Layout() {
  return (
    <>
      <header>
        <Link to="/">
          <h1>Planinarske staze</h1>
        </Link>
        {/* TODO (Ranković, Navbar): temporary links until the shared Navbar exists. */}
        <nav>
          <Link to="/trails">Staze</Link>
          <Link to="/favorites">Omiljene</Link>
        </nav>
      </header>
      <main>
        <Outlet />
      </main>
    </>
  )
}
