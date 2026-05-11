import { useCallback, useEffect, useRef, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { CheckCircle, XCircle } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Card, CardContent } from '@/components/ui/Card'
import { MusicCard } from '@/components/game/MusicCard'
import { Timeline } from '@/components/game/Timeline'
import { AudioPlayer } from '@/components/game/AudioPlayer'
import { PlayerList } from '@/components/game/PlayerList'
import { TurnIndicator } from '@/components/game/TurnIndicator'
import { useAuth } from '@/hooks/useAuth'
import { useRoomStore } from '@/stores/roomStore'
import { useGameStore } from '@/stores/gameStore'
import { getSocket } from '@/websocket/socket'
import { WS_EVENTS } from '@/websocket/events'
import { useToast } from '@/stores/uiStore'
import type { CardPlacedEvent, TimelineEntry, Track, TurnStartEvent } from '@/types/game'

type PlacementFeedback = { correct: boolean; year: number } | null

export default function GamePage() {
  const { roomId } = useParams<{ roomId: string }>()
  const navigate = useNavigate()
  const { user } = useAuth()
  const { room } = useRoomStore()
  const {
    sessionId,
    currentTrack,
    myTimeline,
    scores,
    currentPlayerId,
    roundNumber,
    winner,
    isPlacingCard,
    handleTurnStart,
    handleCardPlaced,
    handleGameEnded,
    setPlacingCard,
  } = useGameStore()
  const toast = useToast()

  const [feedback, setFeedback] = useState<PlacementFeedback>(null)
  // Cache revealed track info (year becomes known after placement)
  const [trackCache, setTrackCache] = useState<Record<string, Track>>({})

  const isMyTurn = currentPlayerId === user?.id

  // Wire up game WebSocket events
  useEffect(() => {
    const socket = getSocket()

    const onTurnStart = (data: TurnStartEvent) => {
      handleTurnStart(data)
      if (data.track) {
        setTrackCache((prev) => ({ ...prev, [data.track!.track_id]: data.track! }))
      }
    }

    const onCardPlaced = (data: CardPlacedEvent) => {
      handleCardPlaced(data, user?.id ?? '')
      // Update track cache with revealed year
      if (trackCache[data.track_id]) {
        setTrackCache((prev) => ({
          ...prev,
          [data.track_id]: { ...prev[data.track_id], release_year: data.correct_year },
        }))
      }
      if (data.player_id === user?.id) {
        setFeedback({ correct: data.correct, year: data.correct_year })
        setTimeout(() => setFeedback(null), 2500)
      }
    }

    const onGameEnded = (data: Parameters<typeof handleGameEnded>[0]) => {
      handleGameEnded(data)
      setTimeout(() => navigate(`/results/${roomId}`), 2000)
    }

    socket.on(WS_EVENTS.TURN_START, onTurnStart)
    socket.on(WS_EVENTS.CARD_PLACED, onCardPlaced)
    socket.on(WS_EVENTS.GAME_ENDED, onGameEnded)

    return () => {
      socket.off(WS_EVENTS.TURN_START, onTurnStart)
      socket.off(WS_EVENTS.CARD_PLACED, onCardPlaced)
      socket.off(WS_EVENTS.GAME_ENDED, onGameEnded)
    }
  }, [user?.id, trackCache])

  const handlePlaceCard = useCallback((position: number) => {
    if (!sessionId || !currentTrack || !isMyTurn || isPlacingCard) return
    setPlacingCard(true)
    getSocket().emit(WS_EVENTS.GAME_PLACE_CARD, {
      session_id: sessionId,
      track_id: currentTrack.track_id,
      position,
    })
  }, [sessionId, currentTrack, isMyTurn, isPlacingCard, setPlacingCard])

  const currentPlayerName = room?.players.find((p) => p.user.id === currentPlayerId)?.user.display_name ?? 'Player'

  return (
    <div className="flex flex-col h-screen overflow-hidden">
      {/* Top bar */}
      <div className="flex items-center gap-4 px-6 py-3 border-b border-glass-border bg-surface-100/80 backdrop-blur-md flex-shrink-0">
        <TurnIndicator
          isMyTurn={isMyTurn}
          currentPlayerName={currentPlayerName}
          roundNumber={roundNumber}
        />
        <div className="flex-1" />
        {room && (
          <div className="hidden md:flex items-center gap-2 text-xs text-white/40">
            {Object.entries(scores)
              .sort(([, a], [, b]) => b - a)
              .slice(0, 3)
              .map(([playerId, score]) => {
                const player = room.players.find((p) => p.user.id === playerId)
                return player ? (
                  <span key={playerId} className="flex items-center gap-1">
                    <span className="font-medium text-white/70">{player.user.display_name.split(' ')[0]}</span>
                    <span className="text-brand-400 font-bold">{score}</span>
                  </span>
                ) : null
              })}
          </div>
        )}
      </div>

      {/* Main game area */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left: Player list */}
        {room && (
          <div className="hidden lg:flex flex-col w-64 border-r border-glass-border p-4 gap-4 flex-shrink-0 overflow-y-auto">
            <h3 className="text-xs font-semibold text-white/40 uppercase tracking-wider">Scoreboard</h3>
            <PlayerList
              players={room.players}
              hostId={room.host_id}
              currentPlayerId={currentPlayerId}
              scores={scores}
            />
          </div>
        )}

        {/* Center: Game */}
        <div className="flex-1 flex flex-col overflow-hidden">
          {/* Current card + player */}
          <div className="flex-shrink-0 p-6 flex flex-col items-center gap-6">
            {currentTrack ? (
              <>
                <AnimatePresence mode="wait">
                  <motion.div
                    key={currentTrack.track_id}
                    initial={{ opacity: 0, y: -30, scale: 0.9 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, scale: 0.8 }}
                    transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                  >
                    <MusicCard track={currentTrack} draggable={isMyTurn} />
                  </motion.div>
                </AnimatePresence>

                {/* Audio player */}
                <Card className="w-80">
                  <CardContent>
                    <AudioPlayer src={currentTrack.preview_url} autoPlay={isMyTurn} />
                  </CardContent>
                </Card>

                {!isMyTurn && (
                  <p className="text-sm text-white/40">
                    Waiting for <span className="text-white/70">{currentPlayerName}</span> to place their card...
                  </p>
                )}
              </>
            ) : (
              <div className="text-center text-white/30 py-8">
                <p>Waiting for next track...</p>
              </div>
            )}
          </div>

          {/* Timeline */}
          <div className="flex-1 flex flex-col justify-end p-6 pt-0">
            <div className="mb-2">
              <h3 className="text-xs font-semibold text-white/40 uppercase tracking-wider mb-2">
                Your Timeline ({myTimeline.length} cards)
              </h3>
              <Timeline
                entries={myTimeline}
                trackCache={trackCache}
                isMyTurn={isMyTurn && !isPlacingCard}
                onPlaceCard={handlePlaceCard}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Placement feedback overlay */}
      <AnimatePresence>
        {feedback && (
          <motion.div
            initial={{ opacity: 0, scale: 0.5 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.5 }}
            className="fixed inset-0 flex items-center justify-center pointer-events-none z-50"
          >
            <div
              className={`flex flex-col items-center gap-3 p-8 rounded-3xl backdrop-blur-xl border ${
                feedback.correct
                  ? 'bg-brand-900/80 border-brand-500/50 text-brand-300'
                  : 'bg-red-900/80 border-red-500/50 text-red-300'
              }`}
            >
              {feedback.correct ? (
                <CheckCircle className="w-16 h-16" />
              ) : (
                <XCircle className="w-16 h-16" />
              )}
              <p className="text-2xl font-bold text-white">
                {feedback.correct ? 'Correct!' : 'Wrong!'}
              </p>
              <p className="text-sm opacity-70">{feedback.year}</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
