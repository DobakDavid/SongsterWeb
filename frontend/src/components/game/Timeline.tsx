import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Plus } from 'lucide-react'
import { TimelineCard } from './MusicCard'
import { cn } from '@/utils/cn'
import type { TimelineEntry, Track } from '@/types/game'

interface TimelineProps {
  entries: TimelineEntry[]
  trackCache: Record<string, Track>
  isMyTurn: boolean
  onPlaceCard: (position: number) => void
  className?: string
}

export function Timeline({ entries, trackCache, isMyTurn, onPlaceCard, className }: TimelineProps) {
  const [hoveredPosition, setHoveredPosition] = useState<number | null>(null)
  const sorted = [...entries].sort((a, b) => a.position - b.position)

  // Total drop zones = entries.length + 1
  const dropZoneCount = sorted.length + 1

  return (
    <div className={cn('relative', className)}>
      <div className="overflow-x-auto pb-4">
        <div className="flex items-center gap-1 min-w-max px-4">
          {Array.from({ length: dropZoneCount }).map((_, i) => (
            <div key={i} className="flex items-center">
              {/* Drop zone */}
              <AnimatePresence>
                <motion.button
                  key={`drop-${i}`}
                  disabled={!isMyTurn}
                  onClick={() => isMyTurn && onPlaceCard(i)}
                  onHoverStart={() => setHoveredPosition(i)}
                  onHoverEnd={() => setHoveredPosition(null)}
                  className={cn(
                    'flex flex-col items-center justify-center w-10 h-20 rounded-xl border-2 border-dashed transition-all duration-200',
                    isMyTurn
                      ? hoveredPosition === i
                        ? 'border-brand-400 bg-brand-500/20 scale-110 cursor-pointer'
                        : 'border-white/20 hover:border-brand-500/50 cursor-pointer'
                      : 'border-white/10 cursor-default'
                  )}
                  whileHover={isMyTurn ? { scale: 1.1 } : {}}
                  whileTap={isMyTurn ? { scale: 0.95 } : {}}
                >
                  {isMyTurn && hoveredPosition === i && (
                    <Plus className="w-4 h-4 text-brand-400" />
                  )}
                </motion.button>
              </AnimatePresence>

              {/* Card at this position */}
              {sorted[i] && (
                <div className="mx-1">
                  <TimelineCard
                    entry={sorted[i]}
                    track={trackCache[sorted[i].track_id]}
                  />
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Timeline line */}
      <div className="absolute bottom-8 left-0 right-0 h-px bg-gradient-to-r from-transparent via-white/20 to-transparent pointer-events-none" />

      {entries.length === 0 && (
        <p className="text-center text-white/30 text-sm py-2">
          {isMyTurn ? 'Choose a position to place your card' : 'Timeline empty'}
        </p>
      )}
    </div>
  )
}
