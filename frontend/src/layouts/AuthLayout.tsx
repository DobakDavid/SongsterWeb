import { Outlet } from 'react-router-dom'
import { Music2 } from 'lucide-react'
import { ToastContainer } from '@/components/ui/Toast'

export function AuthLayout() {
  return (
    <div className="min-h-screen bg-surface text-white flex flex-col">
      {/* Ambient background */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden">
        <div className="absolute -top-40 -left-40 w-96 h-96 bg-brand-900/30 rounded-full blur-3xl" />
        <div className="absolute -bottom-40 -right-40 w-96 h-96 bg-purple-900/20 rounded-full blur-3xl" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-brand-950/20 rounded-full blur-3xl" />
      </div>

      <div className="flex items-center gap-2 p-6 font-display font-bold text-xl">
        <div className="w-8 h-8 rounded-lg bg-brand-500 flex items-center justify-center shadow-glow">
          <Music2 className="w-4 h-4 text-white" />
        </div>
        Songster
      </div>

      <div className="flex-1 flex items-center justify-center p-6 relative z-10">
        <Outlet />
      </div>
      <ToastContainer />
    </div>
  )
}
