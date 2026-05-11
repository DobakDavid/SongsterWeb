import { useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Copy, Crown, Play, CheckCircle, Clock } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { Button } from '@/components/ui/Button'
import { Card, CardContent, CardHeader } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { PlayerList } from '@/components/game/PlayerList'
import { useAuth } from '@/hooks/useAuth'
import { useRoom } from '@/hooks/useRoom'
import { useRoomStore } from '@/stores/roomStore'
import { useGameStore } from '@/stores/gameStore'
import { roomService } from '@/services/roomService'
import { useToast } from '@/stores/uiStore'

export default function RoomLobbyPage() {
  const { roomId } = useParams<{ roomId: string }>()
  const navigate = useNavigate()
  const { user } = useAuth()
  const { room, setRoom } = useRoomStore()
  const { sessionId } = useGameStore()
  const { setReady, startGame, joinRoomWS } = useRoom(roomId)
  const toast = useToast()

  const { data: fetchedRoom } = useQuery({
    queryKey: ['room', roomId],
    queryFn: () => roomService.getRoom(roomId!),
    enabled: !!roomId && !room,
  })

  useEffect(() => {
    if (fetchedRoom && !room) {
      setRoom(fetchedRoom)
      joinRoomWS(fetchedRoom.code)
    }
  }, [fetchedRoom])

  // Navigate to game when session starts
  useEffect(() => {
    if (sessionId) {
      navigate(`/game/${roomId}`)
    }
  }, [sessionId])

  const activeRoom = room || fetchedRoom
  if (!activeRoom) return null

  const isHost = user?.id === activeRoom.host_id
  const myPlayer = activeRoom.players.find((p) => p.user.id === user?.id)
  const allReady = activeRoom.players.every((p) => p.is_ready || p.user.id === activeRoom.host_id)
  const canStart = isHost && activeRoom.players.length >= 2 && allReady

  const copyCode = () => {
    navigator.clipboard.writeText(activeRoom.code)
    toast.success('Copied!', `Room code ${activeRoom.code} copied to clipboard`)
  }

  return (
    <div className="max-w-4xl mx-auto px-6 py-8">
      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-display font-bold text-white">Game Lobby</h1>
            <p className="text-white/50 text-sm mt-1">Waiting for players to join...</p>
          </div>
          <Button variant="secondary" size="sm" onClick={copyCode} className="font-mono gap-2">
            <Copy className="w-4 h-4" />
            {activeRoom.code}
          </Button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Players */}
          <div className="md:col-span-2">
            <Card>
              <CardHeader>
                <h2 className="font-semibold text-white">
                  Players ({activeRoom.players.length}/{activeRoom.max_players})
                </h2>
              </CardHeader>
              <CardContent>
                <PlayerList
                  players={activeRoom.players}
                  hostId={activeRoom.host_id}
                  showReadyState
                />
              </CardContent>
            </Card>
          </div>

          {/* Settings & Actions */}
          <div className="flex flex-col gap-4">
            <Card>
              <CardContent>
                <h3 className="font-medium text-white mb-3 text-sm">Game Settings</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-white/50">Mode</span>
                    <Badge variant="info">{activeRoom.mode}</Badge>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-white/50">Win at</span>
                    <span className="text-white font-medium">{activeRoom.settings.win_score} cards</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-white/50">Turn limit</span>
                    <span className="text-white font-medium">{activeRoom.settings.turn_time_limit}s</span>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Ready / Start */}
            <div className="flex flex-col gap-3">
              {!isHost && (
                <Button
                  variant={myPlayer?.is_ready ? 'secondary' : 'primary'}
                  className="w-full gap-2"
                  onClick={() => setReady(!myPlayer?.is_ready)}
                >
                  {myPlayer?.is_ready ? (
                    <><CheckCircle className="w-4 h-4" /> Ready!</>
                  ) : (
                    <><Clock className="w-4 h-4" /> Click to Ready</>
                  )}
                </Button>
              )}

              {isHost && (
                <Button
                  className="w-full gap-2"
                  disabled={!canStart}
                  onClick={startGame}
                >
                  <Play className="w-4 h-4" />
                  {canStart ? 'Start Game' : activeRoom.players.length < 2 ? 'Need 2+ players' : 'Waiting for ready'}
                </Button>
              )}
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  )
}
