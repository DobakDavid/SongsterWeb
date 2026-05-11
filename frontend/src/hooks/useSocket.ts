import { useCallback, useEffect, useRef } from 'react'
import type { Socket } from 'socket.io-client'
import { connectSocket, disconnectSocket, getSocket } from '@/websocket/socket'
import { useAuthStore } from '@/stores/authStore'
import { useToast } from '@/stores/uiStore'

export function useSocket() {
  const { isAuthenticated } = useAuthStore()
  const toast = useToast()
  const socketRef = useRef<Socket | null>(null)

  useEffect(() => {
    if (!isAuthenticated) return

    const socket = connectSocket()
    socketRef.current = socket

    socket.on('connect', () => {
      // Connected
    })

    socket.on('disconnect', (reason) => {
      if (reason === 'io server disconnect') {
        toast.error('Disconnected', 'Server closed the connection')
      }
    })

    socket.on('connect_error', () => {
      toast.error('Connection error', 'Could not connect to game server')
    })

    return () => {
      socket.off('connect')
      socket.off('disconnect')
      socket.off('connect_error')
    }
  }, [isAuthenticated])

  const emit = useCallback(<T>(event: string, data?: T) => {
    socketRef.current?.emit(event, data)
  }, [])

  const on = useCallback(<T>(event: string, handler: (data: T) => void) => {
    socketRef.current?.on(event, handler)
    return () => { socketRef.current?.off(event, handler) }
  }, [])

  return { socket: socketRef.current, emit, on }
}
