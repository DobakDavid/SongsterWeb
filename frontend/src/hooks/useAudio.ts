import { useCallback, useEffect, useRef, useState } from 'react'

interface AudioState {
  isPlaying: boolean
  currentTime: number
  duration: number
  volume: number
  isLoading: boolean
  error: string | null
}

export function useAudio(src: string | null) {
  const audioRef = useRef<HTMLAudioElement | null>(null)
  const [state, setState] = useState<AudioState>({
    isPlaying: false,
    currentTime: 0,
    duration: 0,
    volume: 0.8,
    isLoading: false,
    error: null,
  })

  useEffect(() => {
    if (!src) {
      audioRef.current?.pause()
      audioRef.current = null
      setState((s) => ({ ...s, isPlaying: false, currentTime: 0, duration: 0 }))
      return
    }

    const audio = new Audio(src)
    audioRef.current = audio
    audio.volume = state.volume

    const handlers = {
      loadstart: () => setState((s) => ({ ...s, isLoading: true, error: null })),
      canplay: () => setState((s) => ({ ...s, isLoading: false, duration: audio.duration })),
      timeupdate: () => setState((s) => ({ ...s, currentTime: audio.currentTime })),
      ended: () => setState((s) => ({ ...s, isPlaying: false, currentTime: 0 })),
      error: () => setState((s) => ({ ...s, isLoading: false, error: 'Could not load audio preview', isPlaying: false })),
    }

    Object.entries(handlers).forEach(([event, handler]) =>
      audio.addEventListener(event, handler)
    )

    return () => {
      audio.pause()
      Object.entries(handlers).forEach(([event, handler]) =>
        audio.removeEventListener(event, handler)
      )
    }
  }, [src])

  const play = useCallback(() => {
    audioRef.current?.play().then(() => setState((s) => ({ ...s, isPlaying: true }))).catch(() => {})
  }, [])

  const pause = useCallback(() => {
    audioRef.current?.pause()
    setState((s) => ({ ...s, isPlaying: false }))
  }, [])

  const toggle = useCallback(() => {
    if (state.isPlaying) pause()
    else play()
  }, [state.isPlaying, play, pause])

  const setVolume = useCallback((volume: number) => {
    if (audioRef.current) audioRef.current.volume = volume
    setState((s) => ({ ...s, volume }))
  }, [])

  const seek = useCallback((time: number) => {
    if (audioRef.current) {
      audioRef.current.currentTime = time
      setState((s) => ({ ...s, currentTime: time }))
    }
  }, [])

  return { ...state, play, pause, toggle, setVolume, seek }
}
