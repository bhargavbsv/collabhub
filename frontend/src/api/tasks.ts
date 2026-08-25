import type { PaginatedResponse, Task, TaskFilters } from '@/types'
import { apiClient } from './client'

export async function fetchTasks(params?: TaskFilters) {
  const { data } = await apiClient.get<PaginatedResponse<Task>>('/tasks/', { params })
  return data
}

export async function fetchTask(taskId: number) {
  const { data } = await apiClient.get<Task>(`/tasks/${taskId}/`)
  return data
}

export async function createTask(payload: {
  project: number
  title: string
  description?: string
  status?: string
  priority?: string
  assignee?: number | null
  due_date?: string | null
}) {
  const { data } = await apiClient.post<Task>('/tasks/', payload)
  return data
}

export async function updateTask(
  taskId: number,
  payload: Partial<{
    title: string
    description: string
    status: string
    priority: string
    assignee: number | null
    due_date: string | null
    position: number
  }>,
) {
  const { data } = await apiClient.patch<Task>(`/tasks/${taskId}/`, payload)
  return data
}

export async function archiveTask(taskId: number) {
  await apiClient.delete(`/tasks/${taskId}/`)
}

export async function reorderTask(taskId: number, position: number) {
  const { data } = await apiClient.post<Task>(`/tasks/${taskId}/reorder/`, { position })
  return data
}
