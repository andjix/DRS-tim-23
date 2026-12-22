import { Outlet } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { RealtimeProvider } from '../context/RealtimeContext'
import Navbar from './Navbar'
import RoleDecisionNotice from './RoleDecisionNotice'

// Common frame for all pages: navigation at the top, page content below.
// Every page is inside Layout, so the WebSocket of RealtimeProvider stays open between pages.
export default function Layout() {
  const { user } = useAuth()

  return (
    <RealtimeProvider>
      <Navbar />
      <main>
        {user !== null && <RoleDecisionNotice />}
        <Outlet />
      </main>
    </RealtimeProvider>
  )
}
