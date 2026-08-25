import type { WorkspaceRole } from '@/types'

export function canManageWorkspace(role: WorkspaceRole | null | undefined): boolean {
  return role === 'OWNER' || role === 'ADMIN'
}

export function canArchiveWorkspace(role: WorkspaceRole | null | undefined): boolean {
  return role === 'OWNER'
}

export function canManageMembers(role: WorkspaceRole | null | undefined): boolean {
  return role === 'OWNER' || role === 'ADMIN'
}

export function canManageProjects(role: WorkspaceRole | null | undefined): boolean {
  return role === 'OWNER' || role === 'ADMIN'
}

export function canArchiveProject(role: WorkspaceRole | null | undefined): boolean {
  return role === 'OWNER' || role === 'ADMIN'
}

export function canArchiveTask(
  role: WorkspaceRole | null | undefined,
  reporterId: number,
  userId: number,
): boolean {
  if (role === 'OWNER' || role === 'ADMIN') return true
  return reporterId === userId
}

export function canModerateComments(role: WorkspaceRole | null | undefined): boolean {
  return role === 'OWNER' || role === 'ADMIN'
}
