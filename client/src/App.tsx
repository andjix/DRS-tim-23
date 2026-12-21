import { BrowserRouter, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import { AuthProvider } from './context/AuthContext'
import FavoritesPage from './pages/FavoritesPage'
import HomePage from './pages/HomePage'
import LoginPage from './pages/LoginPage'
import NotFoundPage from './pages/NotFoundPage'
import TrailDetailPage from './pages/TrailDetailPage'
import TrailFormPage from './pages/TrailFormPage'
import TrailsPage from './pages/TrailsPage'

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route element={<Layout />}>
            <Route path="/" element={<HomePage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/trails" element={<TrailsPage />} />
            <Route path="/trails/new" element={<TrailFormPage />} />
            <Route path="/trails/:id" element={<TrailDetailPage />} />
            <Route path="/trails/:id/edit" element={<TrailFormPage />} />
            <Route path="/favorites" element={<FavoritesPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  )
}
