import { Outlet } from 'react-router-dom'
import { Navbar } from '@/components/layout/Navbar'
import { ToastContainer } from '@/components/ui/Toast'

export function AppLayout() {
  return (
    <div className="min-h-screen bg-surface text-white">
      {/* Ambient background gradient */}
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute top-0 left-1/4 w-96 h-96 bg-brand-900/20 rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 right-1/4 w-64 h-64 bg-purple-900/20 rounded-full blur-3xl" />
      </div>

      <Navbar />
      <main className="pt-16 relative z-10">
        <Outlet />
      </main>
      <ToastContainer />
    </div>
  )
}
