import { useCallback, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useAuthStore } from '@/stores/authStore'
import { authService } from '@/services/authService'

export function useAuth() {
  const { user, isAuthenticated, isLoading, setUser, setLoading, logout: storeLogout } = useAuthStore()
  const queryClient = useQueryClient()

  const { data, isError } = useQuery({
    queryKey: ['auth', 'me'],
    queryFn: authService.getMe,
    retry: false,
    staleTime: 5 * 60 * 1000,
    enabled: true,
  })

  useEffect(() => {
    if (data) {
      setUser(data)
    } else if (isError) {
      setUser(null)
    }
  }, [data, isError, setUser])

  const loginWithSpotify = useCallback(async () => {
    const { url } = await authService.getSpotifyLoginUrl()
    window.location.href = url
  }, [])

  const { mutateAsync: logout } = useMutation({
    mutationFn: authService.logout,
    onSuccess: () => {
      storeLogout()
      queryClient.clear()
    },
  })

  return {
    user,
    isAuthenticated,
    isLoading,
    loginWithSpotify,
    logout,
  }
}
