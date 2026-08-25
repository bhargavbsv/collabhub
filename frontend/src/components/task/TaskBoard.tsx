import { useCallback, useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { fetchTasks, updateTask } from '@/api/tasks'
import type { Task, TaskFilters, TaskStatus } from '@/types'
import { TASK_STATUSES, TASK_STATUS_LABELS } from '@/utils/constants'
import { useToast } from '@/hooks/useToast'
import { useRealtime, isTaskPayload } from '../realtime/RealtimeProvider'
import { getUserFacingErrorMessage } from '@/utils/errors'
import { TaskCard } from './TaskCard'
import { TaskBoardSkeleton } from '../common/Skeleton'
import { EmptyState } from '../common/EmptyState'
import { ErrorState } from '../common/ErrorState'
import { Button } from '../common/Button'
import { Select } from '../common/Select'

const PAGE_SIZE = 20

interface TaskBoardProps {
  filters: TaskFilters
  projectKey?: string
  onCreateTask?: (status: TaskStatus) => void
}

export function TaskBoard({ filters, projectKey, onCreateTask }: TaskBoardProps) {
  const navigate = useNavigate()
  const toast = useToast()
  const { subscribe, onResync } = useRealtime()
  const [tasks, setTasks] = useState<Task[]>([])
  const [loading, setLoading] = useState(true)
  const [loadingMore, setLoadingMore] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [page, setPage] = useState(1)
  const [hasMore, setHasMore] = useState(false)
  const [totalCount, setTotalCount] = useState(0)
  const loadIdRef = useRef(0)

  const loadTasks = useCallback(
    async (pageNum: number, append: boolean) => {
      const currentLoadId = ++loadIdRef.current
      if (append) setLoadingMore(true)
      else setLoading(true)
      setError(null)

      try {
        const data = await fetchTasks({ ...filters, page: pageNum, page_size: PAGE_SIZE })
        if (currentLoadId !== loadIdRef.current) return

        setTasks((prev) => (append ? [...prev, ...data.results] : data.results))
        setHasMore(!!data.next)
        setTotalCount(data.count)
        setPage(pageNum)
      } catch (err) {
        if (currentLoadId !== loadIdRef.current) return
        setError(getUserFacingErrorMessage(err))
      } finally {
        if (currentLoadId === loadIdRef.current) {
          setLoading(false)
          setLoadingMore(false)
        }
      }
    },
    [filters],
  )

  useEffect(() => {
    void loadTasks(1, false)
  }, [loadTasks])

  useEffect(() => {
    return onResync(() => {
      void loadTasks(1, false)
    })
  }, [onResync, loadTasks])

  useEffect(() => {
    return subscribe((event) => {
      if (
        event.type.startsWith('task.') &&
        event.type !== 'task.deleted' &&
        isTaskPayload(event.payload)
      ) {
        const task = event.payload
        if (filters.project && task.project_id !== filters.project) return
        if (filters.workspace && task.workspace_id !== filters.workspace) return
        setTasks((prev) => {
          const exists = prev.find((t) => t.id === task.id)
          if (exists) return prev.map((t) => (t.id === task.id ? task : t))
          return [...prev, task]
        })
      }
      if (event.type === 'task.deleted' && typeof event.payload.id === 'number') {
        setTasks((prev) => prev.filter((t) => t.id !== event.payload.id))
      }
    })
  }, [subscribe, filters.project, filters.workspace])

  const handleStatusChange = async (taskId: number, status: TaskStatus) => {
    try {
      const updated = await updateTask(taskId, { status })
      setTasks((prev) => prev.map((t) => (t.id === taskId ? updated : t)))
      toast.success('Task status updated')
    } catch (err) {
      toast.error(getUserFacingErrorMessage(err))
    }
  }

  if (loading) return <TaskBoardSkeleton />
  if (error) return <ErrorState message={error} onRetry={() => void loadTasks(1, false)} />

  const columns = TASK_STATUSES.map((status) => ({
    status,
    label: TASK_STATUS_LABELS[status],
    tasks: tasks.filter((t) => t.status === status).sort((a, b) => a.position - b.position),
  }))

  const hasTasks = tasks.length > 0

  if (!hasTasks) {
    return (
      <EmptyState
        title="No tasks yet"
        description="Create a task to start organizing work on this project."
        actionLabel="Create task"
        onAction={() => onCreateTask?.('TODO')}
      />
    )
  }

  return (
    <div className="space-y-4">
      <p className="text-sm text-muted-foreground">
        Showing {tasks.length} of {totalCount} tasks
      </p>
      <div className="flex gap-4 overflow-x-auto pb-4">
        {columns.map((col) => (
          <div key={col.status} className="min-w-[280px] flex-1">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-sm font-semibold text-foreground">
                {col.label}
                <span className="ml-2 text-muted-foreground">({col.tasks.length})</span>
              </h3>
              {onCreateTask ? (
                <Button variant="ghost" size="sm" onClick={() => onCreateTask(col.status)}>
                  +
                </Button>
              ) : null}
            </div>
            <div className="space-y-2 min-h-[120px]">
              {col.tasks.map((task) => (
                <div key={task.id} className="space-y-2">
                  <TaskCard
                    task={task}
                    projectKey={projectKey}
                    onClick={() => navigate(`/tasks/${task.id}`)}
                    compact
                  />
                  <Select
                    aria-label={`Change status for ${task.title}`}
                    value={task.status}
                    onChange={(e) => void handleStatusChange(task.id, e.target.value as TaskStatus)}
                    options={TASK_STATUSES.map((s) => ({ value: s, label: TASK_STATUS_LABELS[s] }))}
                    className="text-xs h-8"
                  />
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
      {hasMore ? (
        <div className="flex justify-center">
          <Button
            variant="outline"
            onClick={() => void loadTasks(page + 1, true)}
            isLoading={loadingMore}
          >
            Load more tasks
          </Button>
        </div>
      ) : null}
    </div>
  )
}
