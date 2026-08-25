import type { Notification, PaginatedResponse } from '@/types'
import { apiClient } from './client'

export async function fetchNotifications(params?: { page?: number; is_read?: boolean }) {
  const { data } = await apiClient.get<PaginatedResponse<Notification>>('/notifications/', {
    params,
  })
  return data
}

export async function fetchUnreadCount() {
  const { data } = await apiClient.get<{ count: number }>('/notifications/unread-count/')
  return data.count
}

export async function markNotificationRead(id: number) {
  const { data } = await apiClient.post<Notification>(`/notifications/${id}/read/`)
  return data
}

export async function markAllNotificationsRead() {
  await apiClient.post('/notifications/read-all/')
}
