import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Plus, Hash, Music2, Globe, Lock } from 'lucide-react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { Button } from '@/components/ui/Button'
import { Card, CardContent, CardHeader } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Badge } from '@/components/ui/Badge'
import { Avatar } from '@/components/ui/Avatar'
import { CardSkeleton } from '@/components/ui/LoadingSkeleton'
import { useAuth } from '@/hooks/useAuth'
import { useRoom } from '@/hooks/useRoom'
import { roomService } from '@/services/roomService'
import { connectSocket } from '@/websocket/socket'
import { WS_EVENTS } from '@/websocket/events'
import type { RoomMode } from '@/types/room'

const modeLabels: Record<RoomMode, string> = {
  classic: 'Classic',
  playlist: 'Playlist',
  decade: 'Decade',
}

export default function DashboardPage() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const { createRoom, joinRoomHTTP, joinRoomWS } = useRoom()
  const [joinCode, setJoinCode] = useState('')
  const [isCreating, setIsCreating] = useState(false)

  const { data: rooms, isLoading } = useQuery({
    queryKey: ['rooms'],
    queryFn: () => roomService.listRooms(),
    refetchInterval: 10000,
  })

  const handleCreate = async () => {
    setIsCreating(true)
    try {
      const room = await createRoom({
        mode: 'classic',
        max_players: 8,
        is_private: false,
        settings: { win_score: 10, turn_time_limit: 60, allow_same_year: true, show_year_hint: false },
      })
      connectSocket()
      joinRoomWS(room.code)
      navigate(`/room/${room.id}`)
    } catch (e) {
      console.error(e)
    } finally {
      setIsCreating(false)
    }
  }

  const handleJoin = async () => {
    if (!joinCode.trim()) return
    try {
      const room = await joinRoomHTTP({ code: joinCode.trim().toUpperCase() })
      connectSocket()
      joinRoomWS(room.code)
      navigate(`/room/${room.id}`)
    } catch (e) {
      console.error(e)
    }
  }

  const handleJoinExisting = async (code: string) => {
    const room = await joinRoomHTTP({ code })
    connectSocket()
    joinRoomWS(code)
    navigate(`/room/${room.id}`)
  }

  return (
    <div className="max-w-5xl mx-auto px-6 py-8">
      {/* Header */}
      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="mb-8">
        <h1 className="text-3xl font-display font-bold text-white mb-1">
          Welcome back, {user?.display_name?.split(' ')[0]}
        </h1>
        <p className="text-white/50">Start a new game or join an existing one</p>
      </motion.div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4 mb-8">
        {[
          { label: 'Games Played', value: user?.total_games ?? 0 },
          { label: 'Wins', value: user?.total_wins ?? 0 },
          { label: 'Win Rate', value: user?.total_games ? `${Math.round((user.total_wins / user.total_games) * 100)}%` : '—' },
        ].map(({ label, value }) => (
          <Card key={label}>
            <CardContent className="py-4">
              <p className="text-2xl font-bold text-white">{value}</p>
              <p className="text-xs text-white/40 mt-1">{label}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Actions */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-10">
        <Card>
          <CardHeader>
            <h2 className="font-semibold text-white flex items-center gap-2">
              <Plus className="w-4 h-4 text-brand-400" /> Create Room
            </h2>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-white/50 mb-4">Start a new game and invite friends with a code</p>
            <Button className="w-full" onClick={handleCreate} isLoading={isCreating}>
              Create New Room
            </Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <h2 className="font-semibold text-white flex items-center gap-2">
              <Hash className="w-4 h-4 text-brand-400" /> Join by Code
            </h2>
          </CardHeader>
          <CardContent>
            <div className="flex gap-2">
              <Input
                placeholder="Enter room code"
                value={joinCode}
                onChange={(e) => setJoinCode(e.target.value.toUpperCase())}
                maxLength={8}
                onKeyDown={(e) => e.key === 'Enter' && handleJoin()}
                className="font-mono tracking-widest uppercase"
              />
              <Button onClick={handleJoin} disabled={!joinCode.trim()}>Join</Button>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Public rooms */}
      <div>
        <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Globe className="w-4 h-4 text-brand-400" /> Open Rooms
        </h2>
        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {[1, 2, 3].map((i) => <CardSkeleton key={i} />)}
          </div>
        ) : rooms?.length === 0 ? (
          <div className="text-center py-12 text-white/30">
            <Music2 className="w-10 h-10 mx-auto mb-3 opacity-40" />
            <p>No open rooms. Create one!</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {rooms?.map((room) => (
              <motion.div
                key={room.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
              >
                <Card className="hover:border-white/20 transition-colors cursor-pointer" onClick={() => handleJoinExisting(room.code)}>
                  <CardContent className="flex items-center gap-4">
                    <Avatar src={room.host.avatar_url} name={room.host.display_name} size="md" />
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-medium text-white text-sm">{room.host.display_name}'s game</span>
                        <Badge variant={room.status === 'waiting' ? 'success' : 'info'}>
                          {room.status}
                        </Badge>
                      </div>
                      <div className="flex items-center gap-2 text-xs text-white/40">
                        <span>{modeLabels[room.mode]}</span>
                        <span>·</span>
                        <span>{room.player_count}/{room.max_players} players</span>
                        <span>·</span>
                        <span className="font-mono">{room.code}</span>
                      </div>
                    </div>
                    <Button variant="secondary" size="sm">Join</Button>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
