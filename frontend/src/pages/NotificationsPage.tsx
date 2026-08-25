import { useEffect, useState } from 'react'
import { PageContainer } from '@/components/layout/AppShell'
import { useNotificationStore } from '@/stores/notificationStore'
import { Button } from '@/components/common/Button'
import { ListSkeleton } from '@/components/common/Skeleton'
import { EmptyState } from '@/components/common/EmptyState'
import { Pagination } from '@/components/common/Pagination'
import { formatRelativeTime } from '@/utils/format'
import { cn } from '@/utils/cn'

export default function NotificationsPage() {
  const { notifications, fetchNotifications, markRead, markAllRead, isLoading } = useNotificationStore()
  const [page, setPage] = useState(1)
  const [count, setCount] = useState(0)

  useEffect(() => {
    void fetchNotifications({ page }).then(() => {
      // count from store length approximation - refetch with pagination
    })
    import('@/api/notifications').then(({ fetchNotifications: fetch }) =>
      fetch({ page }).then((data) => setCount(data.count)),
    )
  }, [page, fetchNotifications])

  return (
    <PageContainer className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Notifications</h1>
          <p className="text-muted-foreground">Stay up to date with team activity</p>
        </div>
        <Button variant="outline" size="sm" onClick={() => void markAllRead()}>Mark all read</Button>
      </div>

      {isLoading ? <ListSkeleton /> : notifications.length === 0 ? (
        <EmptyState title="You're all caught up" description="No notifications to show." />
      ) : (
        <>
          <ul className="space-y-2">
            {notifications.map((n) => (
              <li key={n.id}>
                <button
                  type="button"
                  className={cn(
                    'w-full rounded-lg border border-border bg-card px-4 py-4 text-left hover:bg-secondary/50 transition-colors',
                    !n.is_read && 'border-primary/20 bg-secondary/30',
                  )}
                  onClick={() => void markRead(n.id)}
                >
                  <p className="font-medium">{n.title}</p>
                  <p className="mt-1 text-sm text-muted-foreground">{n.message}</p>
                  <p className="mt-2 text-xs text-muted-foreground">{formatRelativeTime(n.created_at)}</p>
                </button>
              </li>
            ))}
          </ul>
          <Pagination count={count} page={page} onPageChange={setPage} />
        </>
      )}
    </PageContainer>
  )
}
