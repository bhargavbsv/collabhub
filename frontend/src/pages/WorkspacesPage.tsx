import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { createWorkspace, fetchWorkspaces } from '@/api/workspaces'
import { PageContainer } from '@/components/layout/AppShell'
import { Button } from '@/components/common/Button'
import { Card, CardDescription, CardTitle } from '@/components/common/Card'
import { CardSkeleton } from '@/components/common/Skeleton'
import { EmptyState } from '@/components/common/EmptyState'
import { ErrorState } from '@/components/common/ErrorState'
import { Input } from '@/components/common/Input'
import { Modal } from '@/components/common/Modal'
import { Pagination } from '@/components/common/Pagination'
import { Textarea } from '@/components/common/Textarea'
import { useWorkspaceStore } from '@/stores/workspaceStore'
import { useToast } from '@/hooks/useToast'
import type { Workspace } from '@/types'
import { formatRelativeTime } from '@/utils/format'
import { getUserFacingErrorMessage } from '@/utils/errors'

export default function WorkspacesPage() {
  const navigate = useNavigate()
  const toast = useToast()
  const ensureCurrentWorkspace = useWorkspaceStore((s) => s.ensureCurrentWorkspace)
  const setCurrentWorkspace = useWorkspaceStore((s) => s.setCurrentWorkspace)
  const [workspaces, setLocalWorkspaces] = useState<Workspace[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [page, setPage] = useState(1)
  const [count, setCount] = useState(0)
  const [createOpen, setCreateOpen] = useState(false)
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [creating, setCreating] = useState(false)

  const load = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await fetchWorkspaces({ page })
      setLocalWorkspaces(data.results)
      ensureCurrentWorkspace(data.results)
      setCount(data.count)
    } catch (err) {
      setError(getUserFacingErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void load()
  }, [page])

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    setCreating(true)
    try {
      const workspace = await createWorkspace({ name, description })
      toast.success('Workspace created')
      setCreateOpen(false)
      setName('')
      setDescription('')
      setCurrentWorkspace(workspace)
      navigate(`/workspaces/${workspace.id}`)
    } catch (err) {
      toast.error(getUserFacingErrorMessage(err))
    } finally {
      setCreating(false)
    }
  }

  if (loading && workspaces.length === 0) {
    return (
      <PageContainer>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => <CardSkeleton key={i} />)}
        </div>
      </PageContainer>
    )
  }

  if (error) return <PageContainer><ErrorState message={error} onRetry={load} /></PageContainer>

  return (
    <PageContainer className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Workspaces</h1>
          <p className="text-muted-foreground">Manage your team workspaces</p>
        </div>
        <Button onClick={() => setCreateOpen(true)}>Create workspace</Button>
      </div>

      {workspaces.length === 0 ? (
        <EmptyState
          title="Create your first workspace"
          description="Workspaces are where your team collaborates on projects and tasks."
          actionLabel="Create workspace"
          onAction={() => setCreateOpen(true)}
        />
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {workspaces.map((ws) => (
              <Link key={ws.id} to={`/workspaces/${ws.id}`} onClick={() => setCurrentWorkspace(ws)}>
                <Card hover>
                  <CardTitle>{ws.name}</CardTitle>
                  <CardDescription className="line-clamp-2">{ws.description || 'No description'}</CardDescription>
                  <div className="mt-4 flex items-center gap-4 text-xs text-muted-foreground">
                    <span>{ws.member_count} members</span>
                    <span>{ws.current_user_role}</span>
                    <span>{formatRelativeTime(ws.updated_at)}</span>
                  </div>
                </Card>
              </Link>
            ))}
          </div>
          <Pagination count={count} page={page} onPageChange={setPage} />
        </>
      )}

      <Modal open={createOpen} onClose={() => setCreateOpen(false)} title="Create workspace">
        <form onSubmit={(e) => void handleCreate(e)} className="space-y-4">
          <Input label="Name" value={name} onChange={(e) => setName(e.target.value)} required />
          <Textarea label="Description" value={description} onChange={(e) => setDescription(e.target.value)} />
          <div className="flex justify-end gap-3">
            <Button type="button" variant="outline" onClick={() => setCreateOpen(false)}>Cancel</Button>
            <Button type="submit" isLoading={creating}>Create</Button>
          </div>
        </form>
      </Modal>
    </PageContainer>
  )
}
