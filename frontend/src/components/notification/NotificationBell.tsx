import { Link } from 'react-router-dom'
import { useEffect, useRef, useState } from 'react'
import { markNotificationRead } from '@/api/notifications'
import { useNotificationStore } from '@/stores/notificationStore'
import { formatRelativeTime } from '@/utils/format'
import { cn } from '@/utils/cn'
import { Button } from '../common/Button'

export function NotificationBell() {
  const [open, setOpen] = useState(false)
  const ref = useRef<HTMLDivElement>(null)
  const { notifications, unreadCount, fetchNotifications, markAllRead } = useNotificationStore()

  useEffect(() => {
    if (open) void fetchNotifications({ page: 1 })
  }, [open, fetchNotifications])

  useEffect(() => {
    const handleClick = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener('mousedown', handleClick)
    return () => document.removeEventListener('mousedown', handleClick)
  }, [])

  const handleMarkRead = async (id: number) => {
    await markNotificationRead(id)
    await useNotificationStore.getState().fetchUnreadCount()
    await fetchNotifications({ page: 1 })
  }

  return (
    <div className="relative" ref={ref}>
      <Button
        variant="ghost"
        size="sm"
        onClick={() => setOpen(!open)}
        aria-label={`Notifications${unreadCount ? `, ${unreadCount} unread` : ''}`}
        aria-expanded={open}
      >
        🔔
        {unreadCount > 0 ? (
          <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-destructive px-1 text-[10px] text-destructive-foreground">
            {unreadCount > 9 ? '9+' : unreadCount}
          </span>
        ) : null}
      </Button>

      {open ? (
        <div className="absolute right-0 top-full z-50 mt-2 w-80 rounded-lg border border-border bg-card shadow-xl">
          <div className="flex items-center justify-between border-b border-border px-4 py-3">
            <span className="font-medium">Notifications</span>
            {unreadCount > 0 ? (
              <button type="button" className="text-xs text-muted-foreground hover:text-foreground" onClick={() => void markAllRead()}>
                Mark all read
              </button>
            ) : null}
          </div>
          <ul className="max-h-80 overflow-y-auto">
            {notifications.length === 0 ? (
              <li className="px-4 py-8 text-center text-sm text-muted-foreground">You're all caught up.</li>
            ) : (
              notifications.slice(0, 8).map((n) => (
                <li key={n.id}>
                  <button
                    type="button"
                    className={cn(
                      'w-full px-4 py-3 text-left hover:bg-secondary transition-colors',
                      !n.is_read && 'bg-secondary/50',
                    )}
                    onClick={() => void handleMarkRead(n.id)}
                  >
                    <p className="text-sm font-medium">{n.title}</p>
                    <p className="text-xs text-muted-foreground mt-0.5 line-clamp-2">{n.message}</p>
                    <p className="text-[10px] text-muted-foreground mt-1">{formatRelativeTime(n.created_at)}</p>
                  </button>
                </li>
              ))
            )}
          </ul>
          <div className="border-t border-border p-2">
            <Link
              to="/notifications"
              className="block rounded-md px-3 py-2 text-center text-sm hover:bg-secondary"
              onClick={() => setOpen(false)}
            >
              View all
            </Link>
          </div>
        </div>
      ) : null}
    </div>
  )
}
