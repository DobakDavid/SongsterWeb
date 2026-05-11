import { create } from 'zustand'
import { devtools } from 'zustand/middleware'
import type { Player, Room } from '@/types/room'

interface RoomState {
  room: Room | null
  isConnected: boolean

  setRoom: (room: Room | null) => void
  updatePlayer: (userId: string, updates: Partial<Player>) => void
  addPlayer: (player: Player) => void
  removePlayer: (userId: string) => void
  setConnected: (connected: boolean) => void
  reset: () => void
}

export const useRoomStore = create<RoomState>()(
  devtools(
    (set) => ({
      room: null,
      isConnected: false,

      setRoom: (room) => set({ room }),

      updatePlayer: (userId, updates) =>
        set((state) => {
          if (!state.room) return state
          return {
            room: {
              ...state.room,
              players: state.room.players.map((p) =>
                p.user.id === userId ? { ...p, ...updates } : p
              ),
            },
          }
        }),

      addPlayer: (player) =>
        set((state) => {
          if (!state.room) return state
          const exists = state.room.players.some((p) => p.user.id === player.user.id)
          if (exists) return state
          return { room: { ...state.room, players: [...state.room.players, player] } }
        }),

      removePlayer: (userId) =>
        set((state) => {
          if (!state.room) return state
          return {
            room: {
              ...state.room,
              players: state.room.players.filter((p) => p.user.id !== userId),
            },
          }
        }),

      setConnected: (isConnected) => set({ isConnected }),

      reset: () => set({ room: null, isConnected: false }),
    }),
    { name: 'RoomStore' }
  )
)
