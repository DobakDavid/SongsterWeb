import type { UserPublic } from './user'

export type RoomStatus = 'waiting' | 'starting' | 'playing' | 'finished'
export type RoomMode = 'classic' | 'playlist' | 'decade'

export interface RoomSettings {
  win_score: number
  turn_time_limit: number
  allow_same_year: boolean
  show_year_hint: boolean
}

export interface Player {
  id: string
  user: UserPublic
  score: number
  is_ready: boolean
  is_connected: boolean
  timeline_count: number
}

export interface Room {
  id: string
  code: string
  host_id: string
  status: RoomStatus
  mode: RoomMode
  max_players: number
  is_private: boolean
  settings: RoomSettings
  players: Player[]
  playlist_id: string | null
  decade: number | null
  created_at: string
}

export interface RoomListItem {
  id: string
  code: string
  status: RoomStatus
  mode: RoomMode
  player_count: number
  max_players: number
  host: UserPublic
}

export interface CreateRoomRequest {
  mode: RoomMode
  max_players: number
  is_private: boolean
  playlist_id?: string
  decade?: number
  settings: Partial<RoomSettings>
}

export interface JoinRoomRequest {
  code: string
}
