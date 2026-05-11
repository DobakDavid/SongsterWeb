import { useEffect } from 'react'
import { motion } from 'framer-motion'
import { Play, Pause, Volume2, VolumeX } from 'lucide-react'
import { useAudio } from '@/hooks/useAudio'
import { cn } from '@/utils/cn'

interface AudioPlayerProps {
  src: string | null
  autoPlay?: boolean
  className?: string
}

export function AudioPlayer({ src, autoPlay = false, className }: AudioPlayerProps) {
  const { isPlaying, currentTime, duration, volume, isLoading, error, play, pause, toggle, setVolume, seek } =
    useAudio(src)

  useEffect(() => {
    if (autoPlay && src) play()
  }, [src, autoPlay])

  const progress = duration > 0 ? (currentTime / duration) * 100 : 0

  return (
    <div className={cn('flex flex-col gap-3', className)}>
      {/* Waveform visualizer (animated bars) */}
      <div className="flex items-center justify-center gap-1 h-12">
        {Array.from({ length: 24 }).map((_, i) => (
          <motion.div
            key={i}
            className={cn('w-1 rounded-full', isPlaying ? 'bg-brand-400' : 'bg-white/20')}
            animate={isPlaying ? {
              height: [
                `${20 + Math.random() * 60}%`,
                `${20 + Math.random() * 60}%`,
                `${20 + Math.random() * 60}%`,
              ],
            } : { height: '20%' }}
            transition={isPlaying ? {
              duration: 0.4 + (i % 5) * 0.1,
              repeat: Infinity,
              repeatType: 'reverse',
              ease: 'easeInOut',
            } : {}}
          />
        ))}
      </div>

      {/* Progress bar */}
      <div className="flex items-center gap-3">
        <span className="text-xs text-white/40 w-10 text-right">{formatTime(currentTime)}</span>
        <div
          className="flex-1 h-1.5 bg-white/10 rounded-full cursor-pointer relative overflow-hidden"
          onClick={(e) => {
            const rect = e.currentTarget.getBoundingClientRect()
            const x = e.clientX - rect.left
            seek((x / rect.width) * duration)
          }}
        >
          <motion.div
            className="absolute left-0 top-0 h-full bg-brand-500 rounded-full"
            style={{ width: `${progress}%` }}
          />
        </div>
        <span className="text-xs text-white/40 w-10">{formatTime(duration)}</span>
      </div>

      {/* Controls */}
      <div className="flex items-center justify-center gap-4">
        <button
          onClick={() => setVolume(volume === 0 ? 0.8 : 0)}
          className="text-white/40 hover:text-white/70 transition-colors"
        >
          {volume === 0 ? <VolumeX className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />}
        </button>

        <motion.button
          whileTap={{ scale: 0.9 }}
          whileHover={{ scale: 1.05 }}
          onClick={toggle}
          disabled={!src || isLoading}
          className={cn(
            'w-12 h-12 rounded-full flex items-center justify-center transition-all',
            'bg-brand-500 hover:bg-brand-400 shadow-glow hover:shadow-glow-lg',
            'disabled:opacity-50 disabled:cursor-not-allowed'
          )}
        >
          {isLoading ? (
            <svg className="animate-spin w-5 h-5 text-white" viewBox="0 0 24 24" fill="none">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
          ) : isPlaying ? (
            <Pause className="w-5 h-5 text-white" />
          ) : (
            <Play className="w-5 h-5 text-white ml-0.5" />
          )}
        </motion.button>

        <input
          type="range"
          min={0}
          max={1}
          step={0.05}
          value={volume}
          onChange={(e) => setVolume(Number(e.target.value))}
          className="w-16 accent-brand-500"
        />
      </div>

      {error && <p className="text-xs text-red-400 text-center">{error}</p>}
    </div>
  )
}

function formatTime(seconds: number): string {
  const m = Math.floor(seconds / 60)
  const s = Math.floor(seconds % 60)
  return `${m}:${s.toString().padStart(2, '0')}`
}
