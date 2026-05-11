import { Outlet } from 'react-router-dom'
import { ToastContainer } from '@/components/ui/Toast'

export function GameLayout() {
  return (
    <div className="min-h-screen bg-surface text-white overflow-hidden">
      {/* Subtle ambient */}
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute top-0 right-0 w-64 h-64 bg-brand-900/10 rounded-full blur-3xl" />
      </div>
      <div className="relative z-10 h-screen flex flex-col">
        <Outlet />
      </div>
      <ToastContainer />
    </div>
  )
}
