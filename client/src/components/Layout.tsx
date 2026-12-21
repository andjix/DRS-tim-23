import { Outlet } from 'react-router-dom'
import Navbar from './Navbar'

// Common frame for all pages: navigation at the top, page content below.
export default function Layout() {
  return (
    <>
      <Navbar />
      <main>
        <Outlet />
      </main>
    </>
  )
}
