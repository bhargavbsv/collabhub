import type { Membership, PaginatedResponse, Workspace, WorkspaceRole } from '@/types'
import { apiClient } from './client'

export async function fetchWorkspaces(params?: { page?: number; include_archived?: boolean }) {
  const { data } = await apiClient.get<PaginatedResponse<Workspace>>('/workspaces/', { params })
  return data
}

export async function fetchWorkspace(id: number) {
  const { data } = await apiClient.get<Workspace>(`/workspaces/${id}/`)
  return data
}

export async function createWorkspace(payload: { name: string; description?: string }) {
  const { data } = await apiClient.post<Workspace>('/workspaces/', payload)
  return data
}

export async function updateWorkspace(id: number, payload: { name?: string; description?: string }) {
  const { data } = await apiClient.patch<Workspace>(`/workspaces/${id}/`, payload)
  return data
}

export async function archiveWorkspace(id: number) {
  const { data } = await apiClient.post<Workspace>(`/workspaces/${id}/archive/`)
  return data
}

export async function fetchMembers(workspaceId: number, params?: { page?: number }) {
  const { data } = await apiClient.get<PaginatedResponse<Membership>>(
    `/workspaces/${workspaceId}/members/`,
    { params },
  )
  return data
}

export async function addMember(workspaceId: number, payload: { email: string; role?: WorkspaceRole }) {
  const { data } = await apiClient.post<Membership>(`/workspaces/${workspaceId}/members/`, payload)
  return data
}

export async function updateMemberRole(workspaceId: number, memberId: number, role: WorkspaceRole) {
  const { data } = await apiClient.patch<Membership>(
    `/workspaces/${workspaceId}/members/${memberId}/`,
    { role },
  )
  return data
}

export async function removeMember(workspaceId: number, memberId: number) {
  await apiClient.delete(`/workspaces/${workspaceId}/members/${memberId}/`)
}

export async function leaveWorkspace(workspaceId: number) {
  await apiClient.post(`/workspaces/${workspaceId}/members/leave/`)
}
