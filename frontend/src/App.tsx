import { lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { AppLayout } from '@/layouts/AppLayout'
import { AuthLayout } from '@/layouts/AuthLayout'
import { GameLayout } from '@/layouts/GameLayout'
import { useAuth } from '@/hooks/useAuth'
import { Skeleton } from '@/components/ui/LoadingSkeleton'

const LandingPage = lazy(() => import('@/pages/LandingPage'))
const LoginPage = lazy(() => import('@/pages/LoginPage'))
const DashboardPage = lazy(() => import('@/pages/DashboardPage'))
const RoomLobbyPage = lazy(() => import('@/pages/RoomLobbyPage'))
const GamePage = lazy(() => import('@/pages/GamePage'))
const ResultsPage = lazy(() => import('@/pages/ResultsPage'))
const ProfilePage = lazy(() => import('@/pages/ProfilePage'))

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, isLoading } = useAuth()
  if (isLoading) return <FullPageSpinner />
  if (!isAuthenticated) return <Navigate to="/login" replace />
  return <>{children}</>
}

function FullPageSpinner() {
  return (
    <div className="min-h-screen bg-surface flex items-center justify-center">
      <Skeleton className="w-48 h-2 rounded-full" />
    </div>
  )
}

export default function App() {
  return (
    <Suspense fallback={<FullPageSpinner />}>
      <Routes>
        {/* Public */}
        <Route path="/" element={<LandingPage />} />
        <Route element={<AuthLayout />}>
          <Route path="/login" element={<LoginPage />} />
        </Route>

        {/* Protected app routes */}
        <Route element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/room/:roomId" element={<RoomLobbyPage />} />
          <Route path="/profile" element={<ProfilePage />} />
          <Route path="/results/:roomId" element={<ResultsPage />} />
        </Route>

        {/* Game (fullscreen) */}
        <Route element={<ProtectedRoute><GameLayout /></ProtectedRoute>}>
          <Route path="/game/:roomId" element={<GamePage />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  )
}
