import { create } from 'zustand'
import * as notificationApi from '@/api/notifications'
import type { Notification } from '@/types'

interface NotificationState {
  notifications: Notification[]
  unreadCount: number
  isLoading: boolean
  fetchNotifications: (params?: { page?: number }) => Promise<void>
  fetchUnreadCount: () => Promise<void>
  markRead: (id: number) => Promise<void>
  markAllRead: () => Promise<void>
  addNotification: (notification: Notification) => void
  setUnreadCount: (count: number) => void
  resetUserState: () => void
}

export const useNotificationStore = create<NotificationState>((set, get) => ({
  notifications: [],
  unreadCount: 0,
  isLoading: false,

  fetchNotifications: async (params) => {
    set({ isLoading: true })
    try {
      const data = await notificationApi.fetchNotifications(params)
      set({ notifications: data.results })
    } finally {
      set({ isLoading: false })
    }
  },

  fetchUnreadCount: async () => {
    const count = await notificationApi.fetchUnreadCount()
    set({ unreadCount: count })
  },

  markRead: async (id) => {
    const updated = await notificationApi.markNotificationRead(id)
    set((state) => ({
      notifications: state.notifications.map((n) => (n.id === id ? updated : n)),
      unreadCount: Math.max(0, state.unreadCount - (updated.is_read ? 1 : 0)),
    }))
    await get().fetchUnreadCount()
  },

  markAllRead: async () => {
    await notificationApi.markAllNotificationsRead()
    set((state) => ({
      notifications: state.notifications.map((n) => ({ ...n, is_read: true })),
      unreadCount: 0,
    }))
  },

  addNotification: (notification) => {
    set((state) => ({
      notifications: [notification, ...state.notifications],
      unreadCount: notification.is_read ? state.unreadCount : state.unreadCount + 1,
    }))
  },

  setUnreadCount: (count) => set({ unreadCount: count }),

  resetUserState: () => set({ notifications: [], unreadCount: 0, isLoading: false }),
}))
