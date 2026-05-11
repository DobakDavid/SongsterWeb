import { create } from 'zustand'
import { devtools } from 'zustand/middleware'
import type { CardPlacedEvent, GameEndedEvent, GameState, TimelineEntry, Track, TurnStartEvent } from '@/types/game'

interface GameStore {
  sessionId: string | null
  gameState: GameState | null
  currentTrack: Track | null
  myTimeline: TimelineEntry[]
  scores: Record<string, number>
  currentPlayerId: string | null
  roundNumber: number
  winner: GameEndedEvent | null
  isPlacingCard: boolean

  initGame: (sessionId: string, playerOrder: string[], winScore: number, currentPlayerId: string | null, scores: Record<string, number>) => void
  handleTurnStart: (event: TurnStartEvent) => void
  handleCardPlaced: (event: CardPlacedEvent, myUserId: string) => void
  handleGameEnded: (event: GameEndedEvent) => void
  setPlacingCard: (placing: boolean) => void
  reset: () => void
}

const initialState = {
  sessionId: null,
  gameState: null,
  currentTrack: null,
  myTimeline: [],
  scores: {},
  currentPlayerId: null,
  roundNumber: 1,
  winner: null,
  isPlacingCard: false,
}

export const useGameStore = create<GameStore>()(
  devtools(
    (set, get) => ({
      ...initialState,

      initGame: (sessionId, playerOrder, winScore, currentPlayerId, scores) =>
        set({
          sessionId,
          currentPlayerId,
          scores,
          roundNumber: 1,
          winner: null,
          myTimeline: [],
        }),

      handleTurnStart: (event) =>
        set({
          currentPlayerId: event.current_player_id,
          currentTrack: event.track,
          roundNumber: event.round_number,
        }),

      handleCardPlaced: (event, myUserId) =>
        set((state) => {
          const newScores = { ...state.scores, ...event.scores }
          const newTimeline =
            event.player_id === myUserId ? event.timeline : state.myTimeline
          return {
            scores: newScores,
            myTimeline: newTimeline,
            isPlacingCard: false,
          }
        }),

      handleGameEnded: (event) => set({ winner: event, currentTrack: null }),

      setPlacingCard: (isPlacingCard) => set({ isPlacingCard }),

      reset: () => set(initialState),
    }),
    { name: 'GameStore' }
  )
)
