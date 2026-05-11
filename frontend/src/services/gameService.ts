import { api } from './api'
import type { GameState, PlaceCardPayload } from '@/types/game'

export const gameService = {
  async getGameState(sessionId: string): Promise<GameState> {
    const { data } = await api.get<GameState>(`/games/${sessionId}/state`)
    return data
  },

  async placeCard(sessionId: string, payload: Omit<PlaceCardPayload, 'session_id'>): Promise<{ state: GameState }> {
    const { data } = await api.post(`/games/${sessionId}/place`, payload)
    return data
  },
}
