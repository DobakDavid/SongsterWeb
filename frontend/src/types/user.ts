export interface User {
  id: string
  display_name: string
  email: string | null
  avatar_url: string | null
  spotify_id: string
  is_active: boolean
  total_games: number
  total_wins: number
  created_at: string
}

export interface UserPublic {
  id: string
  display_name: string
  avatar_url: string | null
  total_games: number
  total_wins: number
}

export interface SpotifyAuthUrl {
  url: string
  state: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  expires_in: number
}
