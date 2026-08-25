import { useEffect, useMemo, useState } from 'react'
import { useParams, useSearchParams } from 'react-router-dom'
import { archiveProject, fetchProject } from '@/api/projects'
import { fetchMembers, fetchWorkspace } from '@/api/workspaces'
import { PageContainer } from '@/components/layout/AppShell'
import { TaskBoard } from '@/components/task/TaskBoard'
import { TaskFiltersBar } from '@/components/task/TaskFiltersBar'
import { TaskFormModal } from '@/components/task/TaskFormModal'
import { Breadcrumbs } from '@/components/common/Breadcrumbs'
import { Button } from '@/components/common/Button'
import { CardSkeleton } from '@/components/common/Skeleton'
import { ErrorState } from '@/components/common/ErrorState'
import { ConfirmDialog } from '@/components/common/Modal'
import type { Project, TaskPriority, TaskStatus, Workspace } from '@/types'
import { canArchiveProject } from '@/utils/permissions'
import { getUserDisplayName } from '@/utils/format'
import { getUserFacingErrorMessage } from '@/utils/errors'
import { useToast } from '@/hooks/useToast'

export default function ProjectDetailPage() {
  const { workspaceId, projectId } = useParams<{ workspaceId: string; projectId: string }>()
  const wsId = Number(workspaceId)
  const projId = Number(projectId)
  const [searchParams] = useSearchParams()
  const toast = useToast()

  const [workspace, setWorkspace] = useState<Workspace | null>(null)
  const [project, setProject] = useState<Project | null>(null)
  const [members, setMembers] = useState<{ id: number; label: string }[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [taskModalOpen, setTaskModalOpen] = useState(false)
  const [defaultStatus, setDefaultStatus] = useState<TaskStatus>('TODO')
  const [archiveOpen, setArchiveOpen] = useState(false)
  const [boardKey, setBoardKey] = useState(0)

  const filters = useMemo(() => ({
    workspace: wsId,
    project: projId,
    search: searchParams.get('search') || undefined,
    status: (searchParams.get('status') as TaskStatus) || undefined,
    priority: (searchParams.get('priority') as TaskPriority) || undefined,
    assignee: searchParams.get('assignee') ? Number(searchParams.get('assignee')) : undefined,
    ordering: searchParams.get('ordering') || 'position',
  }), [wsId, projId, searchParams])

  const load = async () => {
    setLoading(true)
    setError(null)
    try {
      const [ws, proj, memberData] = await Promise.all([
        fetchWorkspace(wsId),
        fetchProject(wsId, projId),
        fetchMembers(wsId),
      ])
      setWorkspace(ws)
      setProject(proj)
      setMembers(memberData.results.map((m) => ({ id: m.user.id, label: getUserDisplayName(m.user) })))
    } catch (err) {
      setError(getUserFacingErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (wsId && projId) void load()
  }, [wsId, projId])

  const handleArchive = async () => {
    try {
      await archiveProject(wsId, projId)
      toast.success('Project archived')
      setArchiveOpen(false)
      await load()
    } catch (err) {
      toast.error(getUserFacingErrorMessage(err))
    }
  }

  if (loading) return <PageContainer><CardSkeleton /></PageContainer>
  if (error || !workspace || !project) return <PageContainer><ErrorState message={error || 'Project not found'} onRetry={load} /></PageContainer>

  return (
    <PageContainer className="space-y-6">
      <Breadcrumbs
        items={[
          { label: 'Workspaces', href: '/workspaces' },
          { label: workspace.name, href: `/workspaces/${wsId}` },
          { label: project.name },
        ]}
      />

      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">{project.name}</h1>
          <p className="mt-1 font-mono text-sm text-muted-foreground">{project.key}</p>
          <p className="mt-2 text-muted-foreground">{project.description || 'No description'}</p>
          <p className="mt-1 text-sm text-muted-foreground">{project.task_count ?? 0} tasks</p>
        </div>
        <div className="flex gap-2">
          <Button onClick={() => { setDefaultStatus('TODO'); setTaskModalOpen(true) }}>New task</Button>
          {canArchiveProject(workspace.current_user_role) ? (
            <Button variant="outline" onClick={() => setArchiveOpen(true)}>Archive</Button>
          ) : null}
        </div>
      </div>

      <TaskFiltersBar members={members} />

      <TaskBoard
        key={boardKey}
        filters={filters}
        projectKey={project.key}
        onCreateTask={(status) => { setDefaultStatus(status); setTaskModalOpen(true) }}
      />

      <TaskFormModal
        open={taskModalOpen}
        onClose={() => setTaskModalOpen(false)}
        projectId={projId}
        defaultStatus={defaultStatus}
        members={members}
        onSuccess={() => setBoardKey((k) => k + 1)}
      />

      <ConfirmDialog
        open={archiveOpen}
        onClose={() => setArchiveOpen(false)}
        onConfirm={() => void handleArchive()}
        title="Archive project"
        description="This project will be archived and tasks will become read-only."
        confirmLabel="Archive"
        destructive
      />
    </PageContainer>
  )
}
