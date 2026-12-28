import { BrowserRouter, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import ProtectedRoute from './components/ProtectedRoute'
import { AuthProvider } from './context/AuthContext'
import DashboardPage from './pages/admin/DashboardPage'
import RoleRequestsPage from './pages/admin/RoleRequestsPage'
import UsersPage from './pages/admin/UsersPage'
import AuthorPage from './pages/AuthorPage'
import BecomeAuthorPage from './pages/BecomeAuthorPage'
import FavoritesPage from './pages/FavoritesPage'
import HomePage from './pages/HomePage'
import LoginPage from './pages/LoginPage'
import NotFoundPage from './pages/NotFoundPage'
import ProfilePage from './pages/ProfilePage'
import RegisterPage from './pages/RegisterPage'
import TrailDetailPage from './pages/TrailDetailPage'
import TrailFormPage from './pages/TrailFormPage'
import TrailsPage from './pages/TrailsPage'
import MyCrossingsPage from './pages/MyCrossingsPage'

export default function App() {
    return (
        <BrowserRouter>
            <AuthProvider>
                <Routes>
                    <Route element={<Layout />}>
                        <Route path="/" element={<HomePage />} />
                        <Route path="/login" element={<LoginPage />} />
                        <Route path="/register" element={<RegisterPage />} />
                        <Route path="/trails" element={<TrailsPage />} />
                        <Route path="/trails/:id" element={<TrailDetailPage />} />
                        <Route path="/authors/:id" element={<AuthorPage />} />
                        <Route element={<ProtectedRoute />}>
                            <Route path="/favorites" element={<FavoritesPage />} />
                            <Route path="/profile" element={<ProfilePage />} />
                            <Route path="/my-crossings" element={<MyCrossingsPage />} />
                        </Route>
                        <Route element={<ProtectedRoute roles={['author']} />}>
                            <Route path="/trails/new" element={<TrailFormPage />} />
                            <Route path="/trails/:id/edit" element={<TrailFormPage />} />
                        </Route>
                        <Route element={<ProtectedRoute roles={['hiker', 'author']} />}>
                            <Route path="/become-author" element={<BecomeAuthorPage />} />
                        </Route>
                        <Route element={<ProtectedRoute roles={['admin']} />}>
                            <Route path="/admin/dashboard" element={<DashboardPage />} />
                            <Route path="/admin/users" element={<UsersPage />} />
                            <Route path="/admin/role-requests" element={<RoleRequestsPage />} />
                        </Route>
                        <Route path="*" element={<NotFoundPage />} />
                    </Route>
                </Routes>
            </AuthProvider>
        </BrowserRouter>
    )
}