import { useCallback, useEffect } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useRoomStore } from '@/stores/roomStore'
import { useGameStore } from '@/stores/gameStore'
import { roomService } from '@/services/roomService'
import { getSocket } from '@/websocket/socket'
import { WS_EVENTS } from '@/websocket/events'
import { useToast } from '@/stores/uiStore'
import type { CreateRoomRequest, JoinRoomRequest, Player } from '@/types/room'

export function useRoom(roomId?: string) {
  const { room, setRoom, addPlayer, removePlayer, updatePlayer, setConnected } = useRoomStore()
  const { initGame, handleTurnStart, handleCardPlaced, handleGameEnded } = useGameStore()
  const toast = useToast()
  const qc = useQueryClient()

  // WebSocket event wiring
  useEffect(() => {
    const socket = getSocket()

    const handlers: [string, (...args: unknown[]) => void][] = [
      [WS_EVENTS.ROOM_JOINED, (data: { room: typeof room }) => {
        if (data.room) setRoom(data.room as NonNullable<typeof room>)
        setConnected(true)
      }],
      [WS_EVENTS.PLAYER_JOINED, (data: { player: Player }) => addPlayer(data.player)],
      [WS_EVENTS.PLAYER_LEFT, (data: { user_id: string }) => removePlayer(data.user_id)],
      [WS_EVENTS.PLAYER_READY, (data: { user_id: string; is_ready: boolean }) =>
        updatePlayer(data.user_id, { is_ready: data.is_ready })],
      [WS_EVENTS.GAME_STARTED, (data: { session_id: string; player_order: string[]; win_score: number; current_player_id: string; scores: Record<string, number> }) => {
        initGame(data.session_id, data.player_order, data.win_score, data.current_player_id, data.scores)
      }],
      [WS_EVENTS.TURN_START, (data) => handleTurnStart(data as Parameters<typeof handleTurnStart>[0])],
      [WS_EVENTS.CARD_PLACED, (data) => {
        // handleCardPlaced needs user id — resolved in GamePage
      }],
      [WS_EVENTS.GAME_ENDED, (data) => handleGameEnded(data as Parameters<typeof handleGameEnded>[0])],
      [WS_EVENTS.ERROR, (data: { message: string }) => toast.error('Game error', data.message)],
    ]

    handlers.forEach(([event, handler]) => socket.on(event, handler as (...args: unknown[]) => void))
    return () => {
      handlers.forEach(([event, handler]) => socket.off(event, handler as (...args: unknown[]) => void))
    }
  }, [])

  const joinRoomWS = useCallback((code: string) => {
    getSocket().emit(WS_EVENTS.ROOM_JOIN, { code })
  }, [])

  const leaveRoomWS = useCallback(() => {
    getSocket().emit(WS_EVENTS.ROOM_LEAVE, {})
    setRoom(null)
    setConnected(false)
  }, [setRoom, setConnected])

  const setReady = useCallback((ready: boolean) => {
    getSocket().emit(WS_EVENTS.ROOM_READY, { ready })
  }, [])

  const startGame = useCallback(() => {
    getSocket().emit(WS_EVENTS.GAME_START, {})
  }, [])

  const { mutateAsync: createRoom } = useMutation({
    mutationFn: (req: CreateRoomRequest) => roomService.createRoom(req),
    onSuccess: (room) => setRoom(room),
  })

  const { mutateAsync: joinRoomHTTP } = useMutation({
    mutationFn: (req: JoinRoomRequest) => roomService.joinRoom(req),
    onSuccess: (room) => setRoom(room),
  })

  return {
    room,
    createRoom,
    joinRoomHTTP,
    joinRoomWS,
    leaveRoomWS,
    setReady,
    startGame,
  }
}
