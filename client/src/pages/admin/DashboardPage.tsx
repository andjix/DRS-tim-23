import ReportButton from '../../components/ReportButton'
import TopAuthors from '../../components/TopAuthors'

// Overview for the administrator (the route is protected in App.tsx).
export default function DashboardPage() {
  return (
    <>
      <h2>Pregled platforme</h2>
      {/* TODO (Rodić): number of users (authors, hikers) and trails, from /api/admin/stats. */}
      <TopAuthors />
      <ReportButton />
    </>
  )
}
