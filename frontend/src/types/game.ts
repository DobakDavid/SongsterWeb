export interface Track {
  track_id: string
  title: string
  artist: string
  album_art_url: string | null
  preview_url: string | null
  release_year?: number  // Only revealed after placement
}

export interface TimelineEntry {
  track_id: string
  release_year: number
  position: number
}

export interface PlayerGameState {
  player_id: string
  user_id: string
  display_name: string
  avatar_url: string | null
  score: number
  timeline: TimelineEntry[]
  is_current_turn: boolean
}

export interface GameState {
  session_id: string
  room_id: string
  status: 'playing' | 'finished'
  current_player_id: string | null
  current_round: number
  current_track: Track | null
  players: PlayerGameState[]
  win_score: number
  scores: Record<string, number>
  player_order: string[]
}

export interface PlaceCardPayload {
  session_id: string
  track_id: string
  position: number
}

export interface CardPlacedEvent {
  player_id: string
  track_id: string
  position: number
  correct: boolean
  correct_year: number
  scores: Record<string, number>
  timeline: TimelineEntry[]
}

export interface TurnStartEvent {
  current_player_id: string
  round_number: number
  track: Track | null
}

export interface GameEndedEvent {
  winner_id: string
  scores: Record<string, number>
  round_number: number
  reason?: string
}

export type GameEvent =
  | { type: 'game:card_placed'; data: CardPlacedEvent }
  | { type: 'game:turn_start'; data: TurnStartEvent }
  | { type: 'game:ended'; data: GameEndedEvent }
