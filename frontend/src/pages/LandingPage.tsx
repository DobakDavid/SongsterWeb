import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Music2, Play, Users, Trophy, ChevronRight } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Card, CardContent } from '@/components/ui/Card'
import { useAuth } from '@/hooks/useAuth'

const features = [
  { icon: Music2, title: 'Spotify Integration', desc: 'Listen to real track previews from millions of songs' },
  { icon: Users, title: 'Multiplayer', desc: 'Play with up to 8 friends in real-time' },
  { icon: Trophy, title: 'Timeline Challenge', desc: 'Build your chronological music history' },
]

export default function LandingPage() {
  const navigate = useNavigate()
  const { isAuthenticated, loginWithSpotify } = useAuth()

  return (
    <div className="min-h-screen bg-surface text-white overflow-hidden">
      {/* Background */}
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute -top-40 left-1/3 w-[600px] h-[600px] bg-brand-900/25 rounded-full blur-3xl" />
        <div className="absolute bottom-0 right-0 w-96 h-96 bg-purple-900/15 rounded-full blur-3xl" />
      </div>

      <div className="relative z-10 max-w-5xl mx-auto px-6">
        {/* Nav */}
        <nav className="flex items-center justify-between h-16">
          <div className="flex items-center gap-2 font-display font-bold text-xl">
            <div className="w-8 h-8 rounded-lg bg-brand-500 flex items-center justify-center shadow-glow">
              <Music2 className="w-4 h-4 text-white" />
            </div>
            Songster
          </div>
          <Button
            variant="secondary"
            size="sm"
            onClick={() => isAuthenticated ? navigate('/dashboard') : loginWithSpotify()}
          >
            {isAuthenticated ? 'Open App' : 'Sign in with Spotify'}
          </Button>
        </nav>

        {/* Hero */}
        <section className="py-24 flex flex-col items-center text-center">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          >
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-brand-500/20 text-brand-300 border border-brand-500/30 mb-6">
              <span className="w-1.5 h-1.5 rounded-full bg-brand-400 animate-pulse" />
              Now in beta
            </span>
            <h1 className="text-6xl md:text-7xl font-display font-extrabold leading-tight mb-6">
              How well do you{' '}
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-brand-400 to-brand-600">
                know music
              </span>
              ?
            </h1>
            <p className="text-xl text-white/60 max-w-2xl mb-10 leading-relaxed">
              Listen to song previews and build your perfect chronological timeline.
              The player who places the most songs correctly wins.
            </p>
            <div className="flex items-center justify-center gap-4">
              <Button
                size="lg"
                onClick={() => isAuthenticated ? navigate('/dashboard') : loginWithSpotify()}
              >
                <Play className="w-5 h-5" />
                {isAuthenticated ? 'Go to Dashboard' : 'Play Free with Spotify'}
              </Button>
              <Button variant="ghost" size="lg" onClick={() => navigate('/dashboard')}>
                Learn how to play <ChevronRight className="w-4 h-4" />
              </Button>
            </div>
          </motion.div>
        </section>

        {/* Features */}
        <section className="py-16 grid grid-cols-1 md:grid-cols-3 gap-6">
          {features.map((f, i) => (
            <motion.div
              key={f.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 + i * 0.1, duration: 0.5 }}
            >
              <Card className="p-6 h-full">
                <CardContent className="p-0 flex flex-col gap-3">
                  <div className="w-10 h-10 rounded-xl bg-brand-500/20 flex items-center justify-center">
                    <f.icon className="w-5 h-5 text-brand-400" />
                  </div>
                  <h3 className="font-semibold text-white">{f.title}</h3>
                  <p className="text-sm text-white/50 leading-relaxed">{f.desc}</p>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </section>
      </div>
    </div>
  )
}
