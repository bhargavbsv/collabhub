import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchTasks } from '@/api/tasks'
import { fetchWorkspaces } from '@/api/workspaces'
import { fetchNotifications } from '@/api/notifications'
import { PageContainer } from '@/components/layout/AppShell'
import { Card, CardDescription, CardTitle } from '@/components/common/Card'
import { CardSkeleton } from '@/components/common/Skeleton'
import { Button } from '@/components/common/Button'
import type { Task, Workspace } from '@/types'
import { formatRelativeTime, isOverdue } from '@/utils/format'
import { TaskCard } from '@/components/task/TaskCard'

export default function DashboardPage() {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([])
  const [tasks, setTasks] = useState<Task[]>([])
  const [unreadNotifications, setUnreadNotifications] = useState(0)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function load() {
      try {
        const [wsData, taskData, notifData] = await Promise.all([
          fetchWorkspaces(),
          fetchTasks({ ordering: '-updated_at', page_size: 10 }),
          fetchNotifications({ page: 1 }),
        ])
        setWorkspaces(wsData.results)
        setTasks(taskData.results)
        setUnreadNotifications(notifData.results.filter((n) => !n.is_read).length)
      } finally {
        setLoading(false)
      }
    }
    void load()
  }, [])

  const assignedTasks = tasks.filter((t) => t.assignee)
  const overdueTasks = tasks.filter((t) => isOverdue(t.due_date) && t.status !== 'DONE')
  const completedTasks = tasks.filter((t) => t.status === 'DONE')

  if (loading) {
    return (
      <PageContainer>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {Array.from({ length: 4 }).map((_, i) => <CardSkeleton key={i} />)}
        </div>
      </PageContainer>
    )
  }

  return (
    <PageContainer className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="mt-1 text-muted-foreground">Overview of your collaboration activity</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard title="Workspaces" value={workspaces.length} />
        <StatCard title="Recent tasks" value={tasks.length} />
        <StatCard title="Overdue" value={overdueTasks.length} highlight={overdueTasks.length > 0} />
        <StatCard title="Unread notifications" value={unreadNotifications} />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <section>
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-semibold">Recent tasks</h2>
            <Link to="/workspaces"><Button variant="ghost" size="sm">View workspaces</Button></Link>
          </div>
          {tasks.length === 0 ? (
            <Card><CardDescription>No tasks yet. Create a workspace and project to get started.</CardDescription></Card>
          ) : (
            <div className="space-y-2">
              {tasks.slice(0, 5).map((task) => <TaskCard key={task.id} task={task} compact />)}
            </div>
          )}
        </section>

        <section>
          <h2 className="mb-4 text-lg font-semibold">Your workspaces</h2>
          {workspaces.length === 0 ? (
            <Card>
              <CardTitle>Get started</CardTitle>
              <CardDescription>Create your first workspace to begin collaborating.</CardDescription>
              <Link to="/workspaces" className="mt-4 inline-block"><Button size="sm">Create workspace</Button></Link>
            </Card>
          ) : (
            <div className="space-y-3">
              {workspaces.slice(0, 5).map((ws) => (
                <Link key={ws.id} to={`/workspaces/${ws.id}`}>
                  <Card hover>
                    <CardTitle>{ws.name}</CardTitle>
                    <CardDescription>{ws.member_count} members · Updated {formatRelativeTime(ws.updated_at)}</CardDescription>
                  </Card>
                </Link>
              ))}
            </div>
          )}
        </section>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <MiniStat label="Assigned" value={assignedTasks.length} />
        <MiniStat label="Completed" value={completedTasks.length} />
        <MiniStat label="Active projects" value={workspaces.reduce((acc, w) => acc + (w.member_count > 0 ? 1 : 0), 0)} />
      </div>
    </PageContainer>
  )
}

function StatCard({ title, value, highlight }: { title: string; value: number; highlight?: boolean }) {
  return (
    <Card>
      <p className="text-sm text-muted-foreground">{title}</p>
      <p className={`mt-2 text-3xl font-bold ${highlight ? 'text-destructive' : ''}`}>{value}</p>
    </Card>
  )
}

function MiniStat({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-lg border border-border bg-card px-4 py-3">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="text-xl font-semibold">{value}</p>
    </div>
  )
}
