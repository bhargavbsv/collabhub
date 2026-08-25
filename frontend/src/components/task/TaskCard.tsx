import { Link } from 'react-router-dom'
import type { Task, TaskPriority } from '@/types'
import { Badge } from '../common/Badge'
import { Avatar } from '../common/Avatar'
import { cn } from '@/utils/cn'
import { formatDate, isOverdue } from '@/utils/format'
import { TASK_PRIORITY_LABELS, TASK_STATUS_LABELS } from '@/utils/constants'

const priorityVariant: Record<TaskPriority, 'default' | 'secondary' | 'warning' | 'destructive'> = {
  LOW: 'secondary',
  MEDIUM: 'default',
  HIGH: 'warning',
  URGENT: 'destructive',
}

interface TaskCardProps {
  task: Task
  projectKey?: string
  onClick?: () => void
  compact?: boolean
}

export function TaskCard({ task, projectKey, onClick, compact }: TaskCardProps) {
  const content = (
    <>
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          {projectKey ? (
            <span className="text-[10px] font-mono text-muted-foreground uppercase">{projectKey}-{task.id}</span>
          ) : null}
          <h4 className={cn('font-medium text-foreground', compact ? 'text-sm' : 'text-sm')}>{task.title}</h4>
        </div>
        <Badge variant={priorityVariant[task.priority]}>{TASK_PRIORITY_LABELS[task.priority]}</Badge>
      </div>
      {!compact && task.description ? (
        <p className="mt-2 line-clamp-2 text-xs text-muted-foreground">{task.description}</p>
      ) : null}
      <div className="mt-3 flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          {task.assignee ? (
            <Avatar firstName={task.assignee.first_name} lastName={task.assignee.last_name} size="sm" />
          ) : (
            <span className="text-xs text-muted-foreground">Unassigned</span>
          )}
        </div>
        {task.due_date ? (
          <span className={cn('text-xs', isOverdue(task.due_date) && task.status !== 'DONE' ? 'text-destructive' : 'text-muted-foreground')}>
            {formatDate(task.due_date)}
          </span>
        ) : null}
      </div>
      <div className="mt-2">
        <Badge variant="secondary">{TASK_STATUS_LABELS[task.status]}</Badge>
      </div>
    </>
  )

  if (onClick) {
    return (
      <button
        type="button"
        onClick={onClick}
        className="w-full rounded-lg border border-border bg-card p-3 text-left transition-all hover:border-primary/30 hover:shadow-sm"
      >
        {content}
      </button>
    )
  }

  return (
    <Link
      to={`/tasks/${task.id}`}
      className="block rounded-lg border border-border bg-card p-3 transition-all hover:border-primary/30 hover:shadow-sm"
    >
      {content}
    </Link>
  )
}
