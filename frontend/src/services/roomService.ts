import { api } from './api'
import type { CreateRoomRequest, JoinRoomRequest, Room, RoomListItem } from '@/types/room'

export const roomService = {
  async createRoom(request: CreateRoomRequest): Promise<Room> {
    const { data } = await api.post<Room>('/rooms/', request)
    return data
  },

  async joinRoom(request: JoinRoomRequest): Promise<Room> {
    const { data } = await api.post<Room>('/rooms/join', request)
    return data
  },

  async getRoom(roomId: string): Promise<Room> {
    const { data } = await api.get<Room>(`/rooms/${roomId}`)
    return data
  },

  async listRooms(offset = 0, limit = 20): Promise<RoomListItem[]> {
    const { data } = await api.get<RoomListItem[]>('/rooms/', { params: { offset, limit } })
    return data
  },

  async leaveRoom(roomId: string): Promise<void> {
    await api.delete(`/rooms/${roomId}/leave`)
  },
}
