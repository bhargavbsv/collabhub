import type { Comment, PaginatedResponse } from '@/types'
import { apiClient } from './client'

export async function fetchComments(taskId: number, params?: { page?: number }) {
  const { data } = await apiClient.get<PaginatedResponse<Comment>>(
    `/tasks/${taskId}/comments/`,
    { params },
  )
  return data
}

export async function createComment(taskId: number, content: string) {
  const { data } = await apiClient.post<Comment>(`/tasks/${taskId}/comments/`, { content })
  return data
}

export async function updateComment(taskId: number, commentId: number, content: string) {
  const { data } = await apiClient.patch<Comment>(`/tasks/${taskId}/comments/${commentId}/`, {
    content,
  })
  return data
}

export async function deleteComment(taskId: number, commentId: number) {
  await apiClient.delete(`/tasks/${taskId}/comments/${commentId}/`)
}
