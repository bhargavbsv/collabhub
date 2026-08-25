import type { Activity, PaginatedResponse } from '@/types'
import { apiClient } from './client'

export async function fetchActivity(workspaceId: number, params?: { page?: number }) {
  const { data } = await apiClient.get<PaginatedResponse<Activity>>(
    `/workspaces/${workspaceId}/activity/`,
    { params },
  )
  return data
}
