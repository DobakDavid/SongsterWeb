import { motion, AnimatePresence } from 'framer-motion'
import { cn } from '@/utils/cn'

interface TurnIndicatorProps {
  isMyTurn: boolean
  currentPlayerName: string
  roundNumber: number
  className?: string
}

export function TurnIndicator({ isMyTurn, currentPlayerName, roundNumber, className }: TurnIndicatorProps) {
  return (
    <AnimatePresence mode="wait">
      <motion.div
        key={currentPlayerName}
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: 10 }}
        className={cn(
          'flex items-center gap-3 px-4 py-2 rounded-xl',
          isMyTurn
            ? 'bg-brand-500/20 border border-brand-500/40 animate-pulse-glow'
            : 'bg-glass border border-glass-border',
          className
        )}
      >
        <div className={cn('w-2 h-2 rounded-full', isMyTurn ? 'bg-brand-400' : 'bg-white/30')} />
        <span className="text-sm font-medium text-white">
          {isMyTurn ? (
            <span className="text-brand-300">Your turn!</span>
          ) : (
            <span className="text-white/70">{currentPlayerName}'s turn</span>
          )}
        </span>
        <span className="text-xs text-white/30 ml-auto">Round {roundNumber}</span>
      </motion.div>
    </AnimatePresence>
  )
}
