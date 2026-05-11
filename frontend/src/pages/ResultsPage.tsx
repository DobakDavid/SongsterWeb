import { useNavigate, useParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Trophy, RotateCcw, Home } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Card, CardContent } from '@/components/ui/Card'
import { Avatar } from '@/components/ui/Avatar'
import { useAuth } from '@/hooks/useAuth'
import { useRoomStore } from '@/stores/roomStore'
import { useGameStore } from '@/stores/gameStore'

export default function ResultsPage() {
  const navigate = useNavigate()
  const { roomId } = useParams<{ roomId: string }>()
  const { user } = useAuth()
  const { room } = useRoomStore()
  const { winner, scores } = useGameStore()

  const sortedPlayers = room?.players
    .map((p) => ({ ...p, score: scores[p.user.id] ?? 0 }))
    .sort((a, b) => b.score - a.score) ?? []

  const winnerPlayer = sortedPlayers[0]
  const isWinner = winnerPlayer?.user.id === user?.id

  return (
    <div className="min-h-screen flex flex-col items-center justify-center px-6 py-12">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md"
      >
        {/* Trophy animation */}
        <motion.div
          initial={{ scale: 0, rotate: -10 }}
          animate={{ scale: 1, rotate: 0 }}
          transition={{ type: 'spring', stiffness: 200, damping: 15, delay: 0.2 }}
          className="flex justify-center mb-6"
        >
          <div className={`w-24 h-24 rounded-3xl flex items-center justify-center ${isWinner ? 'bg-yellow-500/20 shadow-glow' : 'bg-glass'}`}>
            <Trophy className={`w-12 h-12 ${isWinner ? 'text-yellow-400' : 'text-white/30'}`} />
          </div>
        </motion.div>

        <h1 className="text-3xl font-display font-bold text-center text-white mb-2">
          {isWinner ? 'You Won!' : 'Game Over!'}
        </h1>
        <p className="text-center text-white/50 mb-8 text-sm">
          {isWinner ? 'Congratulations, you built the best timeline!' : `${winnerPlayer?.user.display_name ?? 'Player'} wins this round!`}
        </p>

        {/* Podium */}
        <Card className="mb-6">
          <CardContent className="p-4 space-y-3">
            {sortedPlayers.map((player, rank) => (
              <motion.div
                key={player.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.1 + rank * 0.1 }}
                className={`flex items-center gap-3 p-3 rounded-xl ${rank === 0 ? 'bg-yellow-500/10 border border-yellow-500/20' : 'bg-glass-strong'}`}
              >
                <span className="text-sm font-bold text-white/40 w-6 text-center">#{rank + 1}</span>
                {rank === 0 && <Trophy className="w-4 h-4 text-yellow-400 flex-shrink-0" />}
                <Avatar src={player.user.avatar_url} name={player.user.display_name} size="sm" />
                <span className="flex-1 font-medium text-white text-sm">{player.user.display_name}</span>
                <span className="text-brand-400 font-bold">{player.score} cards</span>
              </motion.div>
            ))}
          </CardContent>
        </Card>

        <div className="flex gap-3">
          <Button variant="secondary" className="flex-1 gap-2" onClick={() => navigate('/dashboard')}>
            <Home className="w-4 h-4" /> Dashboard
          </Button>
          <Button className="flex-1 gap-2" onClick={() => navigate(`/room/${roomId}`)}>
            <RotateCcw className="w-4 h-4" /> Play Again
          </Button>
        </div>
      </motion.div>
    </div>
  )
}
