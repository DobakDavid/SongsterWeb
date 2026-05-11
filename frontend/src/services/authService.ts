import { api } from './api'
import type { SpotifyAuthUrl, User } from '@/types/user'

export const authService = {
  async getSpotifyLoginUrl(): Promise<SpotifyAuthUrl> {
    const { data } = await api.get<SpotifyAuthUrl>('/auth/spotify/login')
    return data
  },

  async getMe(): Promise<User> {
    const { data } = await api.get<User>('/auth/me')
    return data
  },

  async logout(): Promise<void> {
    await api.post('/auth/logout')
  },

  async refresh(): Promise<void> {
    await api.post('/auth/refresh')
  },
}
