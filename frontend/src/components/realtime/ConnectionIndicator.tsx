import { useRealtime } from '@/components/realtime/RealtimeProvider'
import { cn } from '@/utils/cn'

const statusConfig = {
  connected: { label: 'Live', className: 'text-success' },
  connecting: { label: 'Connecting…', className: 'text-muted-foreground' },
  reconnecting: { label: 'Reconnecting…', className: 'text-warning' },
  disconnected: { label: 'Offline', className: 'text-muted-foreground' },
  error: { label: 'Disconnected', className: 'text-destructive' },
} as const

export function ConnectionIndicator() {
  const { status } = useRealtime()
  const config = statusConfig[status]

  if (status === 'connected') return null

  return (
    <span
      className={cn('inline-flex items-center gap-1.5 text-xs', config.className)}
      role="status"
      aria-live="polite"
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current" aria-hidden="true" />
      {config.label}
    </span>
  )
}
