import type { TaskPriority, TaskStatus, WorkspaceRole } from '@/types'

export const TASK_STATUSES: TaskStatus[] = ['TODO', 'IN_PROGRESS', 'REVIEW', 'DONE']

export const TASK_STATUS_LABELS: Record<TaskStatus, string> = {
  TODO: 'To Do',
  IN_PROGRESS: 'In Progress',
  REVIEW: 'Review',
  DONE: 'Done',
}

export const TASK_PRIORITIES: TaskPriority[] = ['LOW', 'MEDIUM', 'HIGH', 'URGENT']

export const TASK_PRIORITY_LABELS: Record<TaskPriority, string> = {
  LOW: 'Low',
  MEDIUM: 'Medium',
  HIGH: 'High',
  URGENT: 'Urgent',
}

export const ROLE_LABELS: Record<WorkspaceRole, string> = {
  OWNER: 'Owner',
  ADMIN: 'Admin',
  MEMBER: 'Member',
}

export const ORDERING_OPTIONS = [
  { value: 'position', label: 'Position' },
  { value: '-created_at', label: 'Newest first' },
  { value: 'created_at', label: 'Oldest first' },
  { value: '-updated_at', label: 'Recently updated' },
  { value: 'due_date', label: 'Due date (asc)' },
  { value: '-due_date', label: 'Due date (desc)' },
  { value: '-priority', label: 'Priority (high first)' },
] as const

export const REFRESH_TOKEN_KEY = 'collabhub_refresh_token'

export const WS_RECONNECT_MAX = 8
export const WS_RECONNECT_BASE_MS = 1000
