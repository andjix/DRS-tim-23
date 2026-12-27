import ReportButton from '../../components/ReportButton'
import TopAuthors from '../../components/TopAuthors'
import AdminStats from '../../components/AdminStats'
// Overview for the administrator (the route is protected in App.tsx).
export default function DashboardPage() {
  return (
    <>
      <h2>Pregled platforme</h2>
      <AdminStats />
      <TopAuthors />
      <ReportButton />
    </>
  )
}
