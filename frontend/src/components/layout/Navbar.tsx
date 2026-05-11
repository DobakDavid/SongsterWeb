import { Link, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Music2, LogOut, User, Settings } from 'lucide-react'
import { Avatar } from '@/components/ui/Avatar'
import { Button } from '@/components/ui/Button'
import { useAuth } from '@/hooks/useAuth'

export function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  return (
    <motion.nav
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      className="fixed top-0 left-0 right-0 z-40 h-16 flex items-center px-6 border-b border-glass-border backdrop-blur-md bg-surface-100/80"
    >
      <Link to="/dashboard" className="flex items-center gap-2 font-display font-bold text-xl text-white">
        <div className="w-8 h-8 rounded-lg bg-brand-500 flex items-center justify-center shadow-glow">
          <Music2 className="w-4 h-4 text-white" />
        </div>
        Songster
      </Link>

      <div className="flex-1" />

      {user && (
        <div className="flex items-center gap-3">
          <Link to="/profile">
            <Avatar src={user.avatar_url} name={user.display_name} size="sm" />
          </Link>
          <Link to="/settings">
            <Button variant="ghost" size="sm">
              <Settings className="w-4 h-4" />
            </Button>
          </Link>
          <Button variant="ghost" size="sm" onClick={handleLogout}>
            <LogOut className="w-4 h-4" />
          </Button>
        </div>
      )}
    </motion.nav>
  )
}
