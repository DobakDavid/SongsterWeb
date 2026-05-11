import { api } from './api'

export interface TrackResult {
  id: string
  title: string
  artist: string
  album: string
  release_year: number
  preview_url: string | null
  album_art_url: string | null
  duration_ms: number
}

export interface PlaylistResult {
  id: string
  name: string
  description: string | null
  image_url: string | null
  track_count: number
  owner: string
}

export const spotifyService = {
  async searchTracks(query: string, limit = 20): Promise<{ tracks: TrackResult[]; total: number }> {
    const { data } = await api.get('/tracks/search', { params: { q: query, limit } })
    return data
  },

  async searchPlaylists(query: string, limit = 10): Promise<PlaylistResult[]> {
    const { data } = await api.get('/spotify/playlists/search', { params: { q: query, limit } })
    return data
  },

  async getPlaylist(playlistId: string): Promise<PlaylistResult> {
    const { data } = await api.get(`/spotify/playlists/${playlistId}`)
    return data
  },
}
