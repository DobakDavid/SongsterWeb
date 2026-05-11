import { useState } from 'react'
import { motion, useMotionValue, useTransform } from 'framer-motion'
import { Music, Calendar } from 'lucide-react'
import { cn } from '@/utils/cn'
import type { Track, TimelineEntry } from '@/types/game'

interface MusicCardProps {
  track: Track
  revealed?: boolean
  draggable?: boolean
  compact?: boolean
  onDragEnd?: (position: number) => void
  className?: string
}

export function MusicCard({
  track,
  revealed = false,
  draggable = false,
  compact = false,
  className,
}: MusicCardProps) {
  const [isFlipped, setIsFlipped] = useState(false)

  if (compact) {
    return (
      <motion.div
        layout
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        className={cn(
          'flex items-center gap-2 bg-glass-strong border border-glass-border rounded-xl px-3 py-2',
          className
        )}
      >
        {track.album_art_url ? (
          <img src={track.album_art_url} alt={track.title} className="w-8 h-8 rounded-lg object-cover" />
        ) : (
          <div className="w-8 h-8 rounded-lg bg-white/10 flex items-center justify-center">
            <Music className="w-4 h-4 text-white/40" />
          </div>
        )}
        <div className="flex-1 min-w-0">
          <p className="text-xs font-medium text-white truncate">{track.title}</p>
          <p className="text-xs text-white/50 truncate">{track.artist}</p>
        </div>
        {revealed && track.release_year && (
          <span className="text-xs font-bold text-brand-400 flex-shrink-0">{track.release_year}</span>
        )}
      </motion.div>
    )
  }

  return (
    <motion.div
      whileHover={draggable ? { scale: 1.03, rotate: 1 } : {}}
      className={cn(
        'relative w-48 h-64 rounded-2xl overflow-hidden cursor-pointer select-none',
        'border border-glass-border shadow-glass',
        draggable && 'cursor-grab active:cursor-grabbing',
        className
      )}
      style={{ perspective: 1000 }}
      onClick={() => setIsFlipped(!isFlipped)}
    >
      <motion.div
        animate={{ rotateY: isFlipped ? 180 : 0 }}
        transition={{ duration: 0.4, type: 'spring', stiffness: 200, damping: 25 }}
        style={{ transformStyle: 'preserve-3d' }}
        className="w-full h-full relative"
      >
        {/* Front — album art */}
        <div
          className="absolute inset-0 rounded-2xl overflow-hidden bg-surface-50"
          style={{ backfaceVisibility: 'hidden' }}
        >
          {track.album_art_url ? (
            <img
              src={track.album_art_url}
              alt={`${track.title} album art`}
              className="w-full h-48 object-cover"
            />
          ) : (
            <div className="w-full h-48 bg-gradient-to-br from-surface-50 to-surface-200 flex items-center justify-center">
              <Music className="w-16 h-16 text-white/20" />
            </div>
          )}
          <div className="p-3">
            <p className="text-sm font-semibold text-white truncate">{track.title}</p>
            <p className="text-xs text-white/60 truncate mt-0.5">{track.artist}</p>
          </div>
          {/* Tap hint */}
          <div className="absolute top-2 right-2 w-6 h-6 rounded-full bg-black/40 flex items-center justify-center">
            <Calendar className="w-3 h-3 text-white/60" />
          </div>
        </div>

        {/* Back — year reveal */}
        <div
          className="absolute inset-0 rounded-2xl overflow-hidden flex flex-col items-center justify-center gap-2 bg-gradient-to-br from-brand-900 to-surface-50"
          style={{ backfaceVisibility: 'hidden', transform: 'rotateY(180deg)' }}
        >
          {revealed ? (
            <>
              <Calendar className="w-8 h-8 text-brand-400" />
              <span className="text-5xl font-bold text-white">{track.release_year}</span>
              <p className="text-xs text-white/60">Release year</p>
            </>
          ) : (
            <>
              <div className="w-16 h-16 rounded-full border-2 border-brand-500/50 flex items-center justify-center">
                <span className="text-2xl">?</span>
              </div>
              <p className="text-sm text-white/60 text-center px-4">Place this card on your timeline</p>
            </>
          )}
        </div>
      </motion.div>
    </motion.div>
  )
}

interface TimelineCardProps {
  entry: TimelineEntry
  track?: Track
}

export function TimelineCard({ entry, track }: TimelineCardProps) {
  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 20, scale: 0.8 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ type: 'spring', stiffness: 300, damping: 25 }}
      className="flex flex-col items-center gap-1 flex-shrink-0"
    >
      <div className="w-16 h-16 rounded-xl overflow-hidden border border-glass-border">
        {track?.album_art_url ? (
          <img src={track.album_art_url} alt="" className="w-full h-full object-cover" />
        ) : (
          <div className="w-full h-full bg-white/10 flex items-center justify-center">
            <Music className="w-6 h-6 text-white/30" />
          </div>
        )}
      </div>
      <span className="text-xs font-bold text-brand-400">{entry.release_year}</span>
    </motion.div>
  )
}
