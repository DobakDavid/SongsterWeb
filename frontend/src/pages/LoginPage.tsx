import { useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Music2 } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { useAuth } from '@/hooks/useAuth'

export default function LoginPage() {
  const { isAuthenticated, isLoading, loginWithSpotify } = useAuth()
  const navigate = useNavigate()

  useEffect(() => {
    if (!isLoading && isAuthenticated) {
      navigate('/dashboard')
    }
  }, [isAuthenticated, isLoading, navigate])

  return (
    <div className="w-full max-w-sm">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
        className="flex flex-col items-center text-center gap-6"
      >
        <div className="w-16 h-16 rounded-2xl bg-brand-500 flex items-center justify-center shadow-glow-lg">
          <Music2 className="w-8 h-8 text-white" />
        </div>

        <div>
          <h1 className="text-3xl font-display font-bold mb-2">Welcome to Songster</h1>
          <p className="text-white/50 text-sm leading-relaxed">
            Sign in with your Spotify account to start playing the music timeline game with friends.
          </p>
        </div>

        <Button
          size="lg"
          className="w-full gap-3"
          onClick={loginWithSpotify}
          isLoading={isLoading}
        >
          {/* Spotify logo SVG */}
          <svg viewBox="0 0 24 24" className="w-5 h-5" fill="currentColor">
            <path d="M12 0C5.4 0 0 5.4 0 12s5.4 12 12 12 12-5.4 12-12S18.66 0 12 0zm5.521 17.34c-.24.359-.66.48-1.021.24-2.82-1.74-6.36-2.101-10.561-1.141-.418.122-.779-.179-.899-.539-.12-.421.18-.78.54-.9 4.56-1.021 8.52-.6 11.64 1.32.42.18.479.659.301 1.02zm1.44-3.3c-.301.42-.841.6-1.262.3-3.239-1.98-8.159-2.58-11.939-1.38-.479.12-1.02-.12-1.14-.6-.12-.48.12-1.021.6-1.141C9.6 9.9 15 10.561 18.72 12.84c.361.181.54.78.241 1.2zm.12-3.36C15.24 8.4 8.82 8.16 5.16 9.301c-.6.179-1.2-.181-1.38-.721-.18-.601.18-1.2.72-1.381 4.26-1.26 11.28-1.02 15.721 1.621.539.3.719 1.02.419 1.56-.299.421-1.02.599-1.559.3z"/>
          </svg>
          Continue with Spotify
        </Button>

        <p className="text-xs text-white/30 max-w-xs leading-relaxed">
          By signing in, you authorize Songster to access your Spotify profile. We never post without your permission.
        </p>
      </motion.div>
    </div>
  )
}
