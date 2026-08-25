import { create } from 'zustand'
import * as authApi from '@/api/auth'
import { setAccessToken, setStoredRefreshToken } from '@/api/client'
import { useNotificationStore } from '@/stores/notificationStore'
import { useWorkspaceStore } from '@/stores/workspaceStore'
import type { User } from '@/types'

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
  isInitialized: boolean
  login: (email: string, password: string) => Promise<void>
  register: (payload: authApi.RegisterPayload) => Promise<void>
  logout: () => Promise<void>
  initialize: () => Promise<void>
  setUser: (user: User | null) => void
}

function clearUserSessionState() {
  useWorkspaceStore.getState().resetUserState()
  useNotificationStore.getState().resetUserState()
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,
  isLoading: false,
  isInitialized: false,

  setUser: (user) => set({ user, isAuthenticated: !!user }),

  initialize: async () => {
    set({ isLoading: true })
    try {
      const user = await authApi.restoreSession()
      set({ user, isAuthenticated: !!user })
    } catch {
      set({ user: null, isAuthenticated: false })
      clearUserSessionState()
    } finally {
      set({ isLoading: false, isInitialized: true })
    }
  },

  login: async (email, password) => {
    set({ isLoading: true })
    try {
      const response = await authApi.login({ email, password })
      set({ user: response.user, isAuthenticated: true })
    } finally {
      set({ isLoading: false })
    }
  },

  register: async (payload) => {
    set({ isLoading: true })
    try {
      const response = await authApi.register(payload)
      set({ user: response.user, isAuthenticated: true })
    } finally {
      set({ isLoading: false })
    }
  },

  logout: async () => {
    set({ isLoading: true })
    try {
      await authApi.logout()
    } finally {
      setAccessToken(null)
      setStoredRefreshToken(null)
      clearUserSessionState()
      set({ user: null, isAuthenticated: false, isLoading: false })
    }
  },
}))

if (typeof window !== 'undefined') {
  window.addEventListener('auth:logout', () => {
    setAccessToken(null)
    setStoredRefreshToken(null)
    clearUserSessionState()
    useAuthStore.setState({ user: null, isAuthenticated: false })
  })
}
