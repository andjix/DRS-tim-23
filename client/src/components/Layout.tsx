import { Link, Outlet } from 'react-router-dom'

// Common frame for all pages: header with navigation, page content below.
export default function Layout() {
  return (
    <>
      <header>
        <Link to="/">
          <h1>Planinarske staze</h1>
        </Link>
      </header>
      <main>
        <Outlet />
      </main>
    </>
  )
}
