import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { archiveTask, fetchTask, updateTask } from '@/api/tasks'
import { fetchProject } from '@/api/projects'
import { fetchMembers, fetchWorkspace } from '@/api/workspaces'
import { PageContainer } from '@/components/layout/AppShell'
import { CommentList } from '@/components/comment/CommentList'
import { Breadcrumbs } from '@/components/common/Breadcrumbs'
import { Badge } from '@/components/common/Badge'
import { Button } from '@/components/common/Button'
import { CardSkeleton } from '@/components/common/Skeleton'
import { ConfirmDialog } from '@/components/common/Modal'
import { Select } from '@/components/common/Select'
import { Textarea } from '@/components/common/Textarea'
import { ErrorState } from '@/components/common/ErrorState'
import type { Task, TaskPriority, TaskStatus, Workspace } from '@/types'
import {
  TASK_PRIORITIES,
  TASK_PRIORITY_LABELS,
  TASK_STATUSES,
  TASK_STATUS_LABELS,
} from '@/utils/constants'
import { canArchiveTask } from '@/utils/permissions'
import { formatDate, formatDateTime, getUserDisplayName } from '@/utils/format'
import { getUserFacingErrorMessage } from '@/utils/errors'
import { useAuthStore } from '@/stores/authStore'
import { useToast } from '@/hooks/useToast'

export default function TaskDetailPage() {
  const { taskId } = useParams<{ taskId: string }>()
  const id = Number(taskId)
  const user = useAuthStore((s) => s.user)
  const toast = useToast()

  const [task, setTask] = useState<Task | null>(null)
  const [workspace, setWorkspace] = useState<Workspace | null>(null)
  const [projectName, setProjectName] = useState('')
  const [projectKey, setProjectKey] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [editing, setEditing] = useState(false)
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [archiveOpen, setArchiveOpen] = useState(false)
  const [saving, setSaving] = useState(false)
  const [members, setMembers] = useState<{ id: number; label: string }[]>([])

  const load = async () => {
    setLoading(true)
    setError(null)
    try {
      const t = await fetchTask(id)
      setTask(t)
      setTitle(t.title)
      setDescription(t.description)
      const [ws, proj, memberData] = await Promise.all([
        fetchWorkspace(t.workspace_id),
        fetchProject(t.workspace_id, t.project_id),
        fetchMembers(t.workspace_id),
      ])
      setWorkspace(ws)
      setProjectName(proj.name)
      setProjectKey(proj.key)
      setMembers(memberData.results.map((m) => ({ id: m.user.id, label: getUserDisplayName(m.user) })))
    } catch (err) {
      setError(getUserFacingErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (id) void load()
  }, [id])

  const handleUpdate = async (payload: Partial<{ title: string; description: string; status: TaskStatus; priority: TaskPriority; assignee: number | null }>) => {
    if (!task) return
    setSaving(true)
    try {
      const updated = await updateTask(task.id, payload)
      setTask(updated)
      toast.success('Task updated')
    } catch (err) {
      toast.error(getUserFacingErrorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  const handleSaveEdit = async () => {
    await handleUpdate({ title, description })
    setEditing(false)
  }

  const handleArchive = async () => {
    if (!task) return
    try {
      await archiveTask(task.id)
      toast.success('Task archived')
      setArchiveOpen(false)
      await load()
    } catch (err) {
      toast.error(getUserFacingErrorMessage(err))
    }
  }

  if (loading) return <PageContainer><CardSkeleton /></PageContainer>
  if (error || !task || !workspace) return <PageContainer><ErrorState message={error || 'Task not found'} onRetry={load} /></PageContainer>

  const canArchive = user && canArchiveTask(workspace.current_user_role, task.reporter.id, user.id)

  return (
    <PageContainer className="space-y-6">
      <Breadcrumbs
        items={[
          { label: 'Workspaces', href: '/workspaces' },
          { label: workspace.name, href: `/workspaces/${workspace.id}` },
          { label: projectName, href: `/workspaces/${workspace.id}/projects/${task.project_id}` },
          { label: task.title },
        ]}
      />

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <div className="rounded-xl border border-border bg-card p-6">
            <div className="flex items-start justify-between gap-4">
              <div className="flex-1">
                <span className="font-mono text-xs text-muted-foreground">{projectKey}-{task.id}</span>
                {editing ? (
                  <div className="mt-2 space-y-3">
                    <input
                      className="w-full rounded-md border border-border bg-background px-3 py-2 text-xl font-bold"
                      value={title}
                      onChange={(e) => setTitle(e.target.value)}
                    />
                    <Textarea value={description} onChange={(e) => setDescription(e.target.value)} rows={4} />
                    <div className="flex gap-2">
                      <Button size="sm" onClick={() => void handleSaveEdit()} isLoading={saving}>Save</Button>
                      <Button size="sm" variant="outline" onClick={() => setEditing(false)}>Cancel</Button>
                    </div>
                  </div>
                ) : (
                  <>
                    <h1 className="mt-1 text-2xl font-bold">{task.title}</h1>
                    <p className="mt-4 text-muted-foreground whitespace-pre-wrap">{task.description || 'No description'}</p>
                    <Button variant="ghost" size="sm" className="mt-4" onClick={() => setEditing(true)}>Edit</Button>
                  </>
                )}
              </div>
            </div>
          </div>

          <section>
            <h2 className="mb-4 text-lg font-semibold">Comments</h2>
            <CommentList taskId={task.id} userRole={workspace.current_user_role} />
          </section>
        </div>

        <aside className="space-y-4">
          <div className="rounded-xl border border-border bg-card p-5 space-y-4">
            <div>
              <label className="text-xs font-medium text-muted-foreground">Status</label>
              <Select
                value={task.status}
                onChange={(e) => void handleUpdate({ status: e.target.value as TaskStatus })}
                options={TASK_STATUSES.map((s) => ({ value: s, label: TASK_STATUS_LABELS[s] }))}
                className="mt-1"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-muted-foreground">Priority</label>
              <Select
                value={task.priority}
                onChange={(e) => void handleUpdate({ priority: e.target.value as TaskPriority })}
                options={TASK_PRIORITIES.map((p) => ({ value: p, label: TASK_PRIORITY_LABELS[p] }))}
                className="mt-1"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-muted-foreground">Assignee</label>
              <Select
                value={task.assignee?.id?.toString() || ''}
                onChange={(e) => void handleUpdate({ assignee: e.target.value ? Number(e.target.value) : null })}
                options={[{ value: '', label: 'Unassigned' }, ...members.map((m) => ({ value: m.id.toString(), label: m.label }))]}
                className="mt-1"
              />
            </div>
            <div>
              <p className="text-xs font-medium text-muted-foreground">Reporter</p>
              <p className="mt-1 text-sm">{getUserDisplayName(task.reporter)}</p>
            </div>
            <div>
              <p className="text-xs font-medium text-muted-foreground">Due date</p>
              <p className="mt-1 text-sm">{formatDate(task.due_date)}</p>
            </div>
            <div>
              <p className="text-xs font-medium text-muted-foreground">Created</p>
              <p className="mt-1 text-sm">{formatDateTime(task.created_at)}</p>
            </div>
            <div>
              <p className="text-xs font-medium text-muted-foreground">Updated</p>
              <p className="mt-1 text-sm">{formatDateTime(task.updated_at)}</p>
            </div>
            {task.is_archived ? <Badge variant="warning">Archived</Badge> : null}
            {canArchive && !task.is_archived ? (
              <Button variant="destructive" size="sm" className="w-full" onClick={() => setArchiveOpen(true)}>
                Archive task
              </Button>
            ) : null}
          </div>

          <Link to={`/workspaces/${workspace.id}/projects/${task.project_id}`}>
            <Button variant="outline" className="w-full">Back to board</Button>
          </Link>
        </aside>
      </div>

      <ConfirmDialog
        open={archiveOpen}
        onClose={() => setArchiveOpen(false)}
        onConfirm={() => void handleArchive()}
        title="Archive task"
        description="This task will be archived and hidden from the board."
        confirmLabel="Archive"
        destructive
      />
    </PageContainer>
  )
}
