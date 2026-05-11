import { motion } from 'framer-motion'
import { Crown, Wifi, WifiOff } from 'lucide-react'
import { Avatar } from '@/components/ui/Avatar'
import { Badge } from '@/components/ui/Badge'
import { cn } from '@/utils/cn'
import type { Player } from '@/types/room'

interface PlayerListProps {
  players: Player[]
  hostId: string
  currentPlayerId?: string | null
  scores?: Record<string, number>
  showReadyState?: boolean
  className?: string
}

export function PlayerList({
  players,
  hostId,
  currentPlayerId,
  scores,
  showReadyState = false,
  className,
}: PlayerListProps) {
  const sorted = [...players].sort((a, b) => {
    const sa = scores?.[a.user.id] ?? 0
    const sb = scores?.[b.user.id] ?? 0
    return sb - sa
  })

  return (
    <div className={cn('flex flex-col gap-2', className)}>
      {sorted.map((player, rank) => (
        <motion.div
          key={player.id}
          layout
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: rank * 0.05 }}
          className={cn(
            'flex items-center gap-3 p-3 rounded-xl transition-all duration-300',
            currentPlayerId === player.user.id
              ? 'bg-brand-500/20 border border-brand-500/40'
              : 'bg-glass border border-glass-border'
          )}
        >
          {/* Rank */}
          {scores && (
            <span className="text-xs font-bold text-white/40 w-5 text-center">
              #{rank + 1}
            </span>
          )}

          <Avatar
            src={player.user.avatar_url}
            name={player.user.display_name}
            size="sm"
          />

          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-1.5">
              <span className="text-sm font-medium text-white truncate">
                {player.user.display_name}
              </span>
              {player.user.id === hostId && (
                <Crown className="w-3 h-3 text-yellow-400 flex-shrink-0" />
              )}
            </div>
          </div>

          <div className="flex items-center gap-2">
            {showReadyState && (
              <Badge variant={player.is_ready ? 'success' : 'default'}>
                {player.is_ready ? 'Ready' : 'Waiting'}
              </Badge>
            )}

            {scores && (
              <span className="text-sm font-bold text-brand-400 min-w-[2rem] text-right">
                {scores[player.user.id] ?? 0}
              </span>
            )}

            {player.is_connected ? (
              <Wifi className="w-3 h-3 text-brand-400" />
            ) : (
              <WifiOff className="w-3 h-3 text-red-400" />
            )}
          </div>
        </motion.div>
      ))}
    </div>
  )
}
