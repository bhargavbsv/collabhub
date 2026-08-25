export interface User {
  id: number
  email: string
  first_name: string
  last_name: string
  date_joined: string
}

export type WorkspaceRole = 'OWNER' | 'ADMIN' | 'MEMBER'

export interface Workspace {
  id: number
  name: string
  description: string
  is_archived: boolean
  member_count: number
  current_user_role: WorkspaceRole | null
  created_at: string
  updated_at: string
}

export interface Membership {
  id: number
  user: User
  role: WorkspaceRole
  joined_at: string
}

export interface Project {
  id: number
  workspace: number
  name: string
  key: string
  description: string
  is_archived: boolean
  task_count?: number
  created_at: string
  updated_at: string
}

export type TaskStatus = 'TODO' | 'IN_PROGRESS' | 'REVIEW' | 'DONE'
export type TaskPriority = 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT'

export interface Task {
  id: number
  project_id: number
  workspace_id: number
  title: string
  description: string
  status: TaskStatus
  priority: TaskPriority
  reporter: User
  assignee: User | null
  due_date: string | null
  position: number
  is_archived: boolean
  created_at: string
  updated_at: string
}

export interface Comment {
  id: number
  task: number
  author: User
  content: string
  created_at: string
  updated_at: string
}

export interface Activity {
  id: number
  workspace: number
  actor: User | null
  event_type: string
  target_type: string
  target_id: number | null
  metadata: Record<string, unknown>
  created_at: string
}

export interface Notification {
  id: number
  recipient: number
  actor: User | null
  notification_type: string
  title: string
  message: string
  metadata: Record<string, unknown>
  is_read: boolean
  created_at: string
}

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface AuthTokens {
  access: string
  refresh: string
}

export interface AuthResponse {
  user: User
  tokens: AuthTokens
}

export interface ApiErrorBody {
  error: {
    code: string
    message: string
    details?: Record<string, string | string[]>
  }
}

export interface WebSocketEvent {
  type: string
  payload: Record<string, unknown>
}

export interface ConnectionEstablishedEvent {
  type: 'connection.established'
  payload: {
    workspace_id: number
    user_id: number
  }
}

export type ThemeMode = 'light' | 'dark' | 'system'

export interface TaskFilters {
  workspace?: number
  project?: number
  status?: TaskStatus
  priority?: TaskPriority
  assignee?: number
  search?: string
  ordering?: string
  include_archived?: boolean
  page?: number
  page_size?: number
}

export interface Toast {
  id: string
  type: 'success' | 'error' | 'info' | 'warning'
  message: string
}
