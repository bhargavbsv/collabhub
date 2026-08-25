import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  addMember,
  archiveWorkspace,
  fetchMembers,
  fetchWorkspace,
  removeMember,
  updateMemberRole,
} from '@/api/workspaces'
import { createProject, fetchProjects } from '@/api/projects'
import { PageContainer } from '@/components/layout/AppShell'
import { ActivityTimeline } from '@/components/activity/ActivityTimeline'
import { Breadcrumbs } from '@/components/common/Breadcrumbs'
import { Button } from '@/components/common/Button'
import { Card, CardDescription, CardTitle } from '@/components/common/Card'
import { ConfirmDialog, Modal } from '@/components/common/Modal'
import { Input } from '@/components/common/Input'
import { Select } from '@/components/common/Select'
import { Textarea } from '@/components/common/Textarea'
import { CardSkeleton } from '@/components/common/Skeleton'
import { ErrorState } from '@/components/common/ErrorState'
import { Badge } from '@/components/common/Badge'
import { useWorkspaceStore } from '@/stores/workspaceStore'
import { useToast } from '@/hooks/useToast'
import { useAuthStore } from '@/stores/authStore'
import type { Membership, Project, Workspace } from '@/types'
import { canArchiveWorkspace, canManageMembers } from '@/utils/permissions'
import { ROLE_LABELS } from '@/utils/constants'
import { getUserDisplayName } from '@/utils/format'
import { getUserFacingErrorMessage } from '@/utils/errors'
import { Avatar } from '@/components/common/Avatar'

export default function WorkspaceDetailPage() {
  const { workspaceId } = useParams<{ workspaceId: string }>()
  const id = Number(workspaceId)
  const toast = useToast()
  const currentUser = useAuthStore((s) => s.user)
  const setCurrentWorkspace = useWorkspaceStore((s) => s.setCurrentWorkspace)
  const [workspace, setWorkspace] = useState<Workspace | null>(null)
  const [projects, setProjects] = useState<Project[]>([])
  const [members, setMembers] = useState<Membership[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [archiveOpen, setArchiveOpen] = useState(false)
  const [createProjectOpen, setCreateProjectOpen] = useState(false)
  const [projectName, setProjectName] = useState('')
  const [projectKey, setProjectKey] = useState('')
  const [projectDescription, setProjectDescription] = useState('')
  const [creatingProject, setCreatingProject] = useState(false)
  const [addMemberOpen, setAddMemberOpen] = useState(false)
  const [memberEmail, setMemberEmail] = useState('')
  const [memberRole, setMemberRole] = useState<'ADMIN' | 'MEMBER'>('MEMBER')
  const [addingMember, setAddingMember] = useState(false)

  const load = async () => {
    setLoading(true)
    setError(null)
    try {
      const [ws, projData, memberData] = await Promise.all([
        fetchWorkspace(id),
        fetchProjects(id),
        fetchMembers(id),
      ])
      setWorkspace(ws)
      setCurrentWorkspace(ws)
      setProjects(projData.results)
      setMembers(memberData.results)
    } catch (err) {
      setError(getUserFacingErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (id) void load()
  }, [id])

  const handleAddMember = async (e: React.FormEvent) => {
    e.preventDefault()
    setAddingMember(true)
    try {
      await addMember(id, { email: memberEmail, role: memberRole })
      toast.success('Member added')
      setAddMemberOpen(false)
      setMemberEmail('')
      await load()
    } catch (err) {
      toast.error(getUserFacingErrorMessage(err))
    } finally {
      setAddingMember(false)
    }
  }

  const handleCreateProject = async (e: React.FormEvent) => {
    e.preventDefault()
    setCreatingProject(true)
    try {
      await createProject(id, {
        name: projectName,
        key: projectKey.toUpperCase(),
        description: projectDescription,
      })
      toast.success('Project created')
      setCreateProjectOpen(false)
      setProjectName('')
      setProjectKey('')
      setProjectDescription('')
      await load()
    } catch (err) {
      toast.error(getUserFacingErrorMessage(err))
    } finally {
      setCreatingProject(false)
    }
  }

  const handleArchive = async () => {
    try {
      await archiveWorkspace(id)
      toast.success('Workspace archived')
      setArchiveOpen(false)
      await load()
    } catch (err) {
      toast.error(getUserFacingErrorMessage(err))
    }
  }

  if (loading) return <PageContainer><CardSkeleton /></PageContainer>
  if (error || !workspace) return <PageContainer><ErrorState message={error || 'Workspace not found'} onRetry={load} /></PageContainer>

  const role = workspace.current_user_role

  return (
    <PageContainer className="space-y-6">
      <Breadcrumbs items={[{ label: 'Workspaces', href: '/workspaces' }, { label: workspace.name }]} />

      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold">{workspace.name}</h1>
            {role ? <Badge variant="secondary">{ROLE_LABELS[role]}</Badge> : null}
          </div>
          <p className="mt-2 text-muted-foreground">{workspace.description || 'No description'}</p>
          <p className="mt-1 text-sm text-muted-foreground">{workspace.member_count} members</p>
        </div>
        {canArchiveWorkspace(role) ? (
          <Button variant="destructive" size="sm" onClick={() => setArchiveOpen(true)}>Archive workspace</Button>
        ) : null}
      </div>

      <section>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold">Projects</h2>
          <Button size="sm" onClick={() => setCreateProjectOpen(true)}>Create project</Button>
        </div>
        {projects.length === 0 ? (
          <Card><CardDescription>No projects yet. Open a project from the workspace projects list.</CardDescription></Card>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {projects.map((project) => (
              <Link key={project.id} to={`/workspaces/${id}/projects/${project.id}`}>
                <Card hover>
                  <CardTitle>{project.name}</CardTitle>
                  <CardDescription>{project.key} · {project.task_count ?? 0} tasks</CardDescription>
                </Card>
              </Link>
            ))}
          </div>
        )}
      </section>

      <section>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold">Members</h2>
          {canManageMembers(role) ? (
            <Button size="sm" variant="outline" onClick={() => setAddMemberOpen(true)}>Add member</Button>
          ) : null}
        </div>
        <ul className="space-y-2">
          {members.map((m) => (
            <li key={m.id} className="flex items-center gap-3 rounded-lg border border-border bg-card px-4 py-3">
              <Avatar firstName={m.user.first_name} lastName={m.user.last_name} />
              <div className="flex-1">
                <p className="text-sm font-medium">{getUserDisplayName(m.user)}</p>
                <p className="text-xs text-muted-foreground">{m.user.email}</p>
              </div>
              {canManageMembers(role) && m.role !== 'OWNER' ? (
                <Select
                  aria-label={`Role for ${m.user.email}`}
                  value={m.role}
                  onChange={(e) => void updateMemberRole(id, m.id, e.target.value as 'ADMIN' | 'MEMBER').then(load).catch((err) => toast.error(getUserFacingErrorMessage(err)))}
                  options={[
                    { value: 'MEMBER', label: 'Member' },
                    { value: 'ADMIN', label: 'Admin' },
                  ]}
                  className="w-28"
                />
              ) : (
                <Badge variant="secondary">{ROLE_LABELS[m.role]}</Badge>
              )}
              {canManageMembers(role) && m.role !== 'OWNER' && m.user.id !== currentUser?.id ? (
                <Button variant="ghost" size="sm" onClick={() => void removeMember(id, m.id).then(load).then(() => toast.success('Member removed')).catch((err) => toast.error(getUserFacingErrorMessage(err)))}>
                  Remove
                </Button>
              ) : null}
            </li>
          ))}
        </ul>
      </section>

      <section>
        <h2 className="mb-4 text-lg font-semibold">Activity</h2>
        <ActivityTimeline workspaceId={id} />
      </section>

      <ConfirmDialog
        open={archiveOpen}
        onClose={() => setArchiveOpen(false)}
        onConfirm={() => void handleArchive()}
        title="Archive workspace"
        description="This workspace will be archived. Projects and tasks will become read-only."
        confirmLabel="Archive"
        destructive
      />

      <Modal open={createProjectOpen} onClose={() => setCreateProjectOpen(false)} title="Create project">
        <form onSubmit={(e) => void handleCreateProject(e)} className="space-y-4">
          <Input label="Name" value={projectName} onChange={(e) => setProjectName(e.target.value)} required />
          <Input
            label="Key"
            value={projectKey}
            onChange={(e) => setProjectKey(e.target.value.toUpperCase())}
            hint="Uppercase letters and numbers only"
            required
          />
          <Textarea label="Description" value={projectDescription} onChange={(e) => setProjectDescription(e.target.value)} />
          <div className="flex justify-end gap-3">
            <Button type="button" variant="outline" onClick={() => setCreateProjectOpen(false)}>Cancel</Button>
            <Button type="submit" isLoading={creatingProject}>Create</Button>
          </div>
        </form>
      </Modal>

      <Modal open={addMemberOpen} onClose={() => setAddMemberOpen(false)} title="Add member">
        <form onSubmit={(e) => void handleAddMember(e)} className="space-y-4">
          <Input label="Email" type="email" value={memberEmail} onChange={(e) => setMemberEmail(e.target.value)} required />
          <Select
            label="Role"
            value={memberRole}
            onChange={(e) => setMemberRole(e.target.value as 'ADMIN' | 'MEMBER')}
            options={[
              { value: 'MEMBER', label: 'Member' },
              { value: 'ADMIN', label: 'Admin' },
            ]}
          />
          <div className="flex justify-end gap-3">
            <Button type="button" variant="outline" onClick={() => setAddMemberOpen(false)}>Cancel</Button>
            <Button type="submit" isLoading={addingMember}>Add</Button>
          </div>
        </form>
      </Modal>
    </PageContainer>
  )
}
