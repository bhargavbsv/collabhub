import type { AuthResponse, User } from '@/types'
import { apiClient, setAccessToken, setStoredRefreshToken } from './client'

export interface RegisterPayload {
  first_name: string
  last_name: string
  email: string
  password: string
  password_confirm: string
}

export interface LoginPayload {
  email: string
  password: string
}

function persistAuth(response: AuthResponse) {
  setAccessToken(response.tokens.access)
  setStoredRefreshToken(response.tokens.refresh)
  return response
}

export async function register(payload: RegisterPayload): Promise<AuthResponse> {
  const { data } = await apiClient.post<AuthResponse>('/auth/register/', payload)
  return persistAuth(data)
}

export async function login(payload: LoginPayload): Promise<AuthResponse> {
  const { data } = await apiClient.post<AuthResponse>('/auth/login/', payload)
  return persistAuth(data)
}

export async function logout(): Promise<void> {
  const refresh = localStorage.getItem('collabhub_refresh_token')
  try {
    if (refresh) {
      await apiClient.post('/auth/logout/', { refresh })
    }
  } finally {
    setAccessToken(null)
    setStoredRefreshToken(null)
  }
}

export async function fetchCurrentUser(): Promise<User> {
  const { data } = await apiClient.get<User>('/auth/me/')
  return data
}

export async function restoreSession(): Promise<User | null> {
  const { getRefreshedAccessToken } = await import('./client')
  const token = await getRefreshedAccessToken()
  if (!token) return null
  return fetchCurrentUser()
}
