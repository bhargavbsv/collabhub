import { useCallback, useEffect, useState } from 'react'
import { fetchActivity } from '@/api/activity'
import type { Activity } from '@/types'
import { formatRelativeTime, getUserDisplayName } from '@/utils/format'
import { useRealtime } from '../realtime/RealtimeProvider'
import { EmptyState } from '../common/EmptyState'
import { ListSkeleton } from '../common/Skeleton'
import { Pagination } from '../common/Pagination'
import { getUserFacingErrorMessage } from '@/utils/errors'
import { ErrorState } from '../common/ErrorState'

interface ActivityTimelineProps {
  workspaceId: number
}

function formatActivityMessage(activity: Activity): string {
  const actor = activity.actor ? getUserDisplayName(activity.actor) : 'Someone'
  const meta = activity.metadata

  switch (activity.event_type) {
    case 'task.created':
      return `${actor} created task "${String(meta.title || 'Untitled')}"`
    case 'task.status_changed':
      return `${actor} moved task to ${String(meta.new_status || meta.status || 'a new status')}`
    case 'task.assigned':
      return `${actor} assigned a task`
    case 'project.created':
      return `${actor} created project ${String(meta.name || meta.key || '')}`
    case 'member.joined':
      return `${actor} added ${String(meta.email || 'a member')} to the workspace`
    case 'comment.created':
      return `${actor} commented on a task`
    default:
      return `${actor} ${activity.event_type.replace(/\./g, ' ')}`
  }
}

export function ActivityTimeline({ workspaceId }: ActivityTimelineProps) {
  const { subscribe } = useRealtime()
  const [activities, setActivities] = useState<Activity[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [page, setPage] = useState(1)
  const [count, setCount] = useState(0)

  const load = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await fetchActivity(workspaceId, { page })
      setActivities(data.results)
      setCount(data.count)
    } catch (err) {
      setError(getUserFacingErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }, [workspaceId, page])

  useEffect(() => {
    void load()
  }, [load])

  useEffect(() => {
    return subscribe((event) => {
      if (event.type === 'activity.created') {
        const activity = event.payload as unknown as Activity
        if (activity.workspace === workspaceId) {
          setActivities((prev) => [activity, ...prev])
        }
      }
    })
  }, [subscribe, workspaceId])

  if (loading && activities.length === 0) return <ListSkeleton count={5} />
  if (error) return <ErrorState message={error} onRetry={load} />

  if (activities.length === 0) {
    return <EmptyState title="No activity yet" description="Workspace activity will appear here." />
  }

  return (
    <div className="space-y-4">
      <ul className="space-y-3">
        {activities.map((activity) => (
          <li key={activity.id} className="flex gap-3 rounded-lg border border-border bg-card px-4 py-3">
            <span className="mt-0.5 text-muted-foreground" aria-hidden="true">●</span>
            <div>
              <p className="text-sm text-foreground">{formatActivityMessage(activity)}</p>
              <p className="text-xs text-muted-foreground mt-1">{formatRelativeTime(activity.created_at)}</p>
            </div>
          </li>
        ))}
      </ul>
      <Pagination count={count} page={page} onPageChange={setPage} />
    </div>
  )
}
