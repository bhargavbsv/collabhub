import type { PaginatedResponse, Project } from '@/types'
import { apiClient } from './client'

export async function fetchProjects(workspaceId: number, params?: { page?: number; include_archived?: boolean }) {
  const { data } = await apiClient.get<PaginatedResponse<Project>>(
    `/workspaces/${workspaceId}/projects/`,
    { params },
  )
  return data
}

export async function fetchProject(workspaceId: number, projectId: number) {
  const { data } = await apiClient.get<Project>(`/workspaces/${workspaceId}/projects/${projectId}/`)
  return data
}

export async function createProject(
  workspaceId: number,
  payload: { name: string; key: string; description?: string },
) {
  const { data } = await apiClient.post<Project>(`/workspaces/${workspaceId}/projects/`, payload)
  return data
}

export async function updateProject(
  workspaceId: number,
  projectId: number,
  payload: { name?: string; description?: string },
) {
  const { data } = await apiClient.patch<Project>(
    `/workspaces/${workspaceId}/projects/${projectId}/`,
    payload,
  )
  return data
}

export async function archiveProject(workspaceId: number, projectId: number) {
  const { data } = await apiClient.post<Project>(
    `/workspaces/${workspaceId}/projects/${projectId}/archive/`,
  )
  return data
}
