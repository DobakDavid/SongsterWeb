import axios, { type AxiosInstance, type AxiosRequestConfig } from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL || ''

export const api: AxiosInstance = axios.create({
  baseURL: `${BASE_URL}/api/v1`,
  withCredentials: true,  // send httpOnly cookies
  headers: { 'Content-Type': 'application/json' },
})

// Auto-refresh on 401
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401 && !error.config._retry) {
      error.config._retry = true
      try {
        await axios.post(`${BASE_URL}/api/v1/auth/refresh`, {}, { withCredentials: true })
        return api(error.config)
      } catch {
        // Refresh failed — redirect to login
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)
