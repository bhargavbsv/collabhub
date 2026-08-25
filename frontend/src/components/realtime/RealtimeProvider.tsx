import { createContext, useCallback, useContext, useMemo } from 'react'
import { useWebSocket } from '@/hooks/useWebSocket'
import { useNotificationStore } from '@/stores/notificationStore'
import { useWorkspaceStore } from '@/stores/workspaceStore'
import type { Task, WebSocketEvent } from '@/types'

type RealtimeHandler = (event: WebSocketEvent) => void
type ResyncHandler = () => void

interface RealtimeContextValue {
  subscribe: (handler: RealtimeHandler) => () => void
  onResync: (handler: ResyncHandler) => () => void
  status: ReturnType<typeof useWebSocket>['status']
}

const RealtimeContext = createContext<RealtimeContextValue | null>(null)

const handlers = new Set<RealtimeHandler>()
const resyncHandlers = new Set<ResyncHandler>()

export function RealtimeProvider({ children }: { children: React.ReactNode }) {
  const currentWorkspace = useWorkspaceStore((s) => s.currentWorkspace)
  const addNotification = useNotificationStore((s) => s.addNotification)
  const fetchUnreadCount = useNotificationStore((s) => s.fetchUnreadCount)

  const handleEvent = useCallback(
    (event: WebSocketEvent) => {
      if (event.type === 'notification.created') {
        const payload = event.payload as unknown as Parameters<typeof addNotification>[0]
        if (payload && typeof payload === 'object' && 'id' in payload) {
          addNotification(payload)
        } else {
          void fetchUnreadCount()
        }
      }

      handlers.forEach((handler) => handler(event))
    },
    [addNotification, fetchUnreadCount],
  )

  const handleReconnect = useCallback(() => {
    void fetchUnreadCount()
    resyncHandlers.forEach((handler) => handler())
  }, [fetchUnreadCount])

  const { status } = useWebSocket({
    workspaceId: currentWorkspace?.id ?? null,
    onEvent: handleEvent,
    onReconnect: handleReconnect,
    enabled: !!currentWorkspace,
  })

  const subscribe = useCallback((handler: RealtimeHandler) => {
    handlers.add(handler)
    return () => handlers.delete(handler)
  }, [])

  const onResync = useCallback((handler: ResyncHandler) => {
    resyncHandlers.add(handler)
    return () => resyncHandlers.delete(handler)
  }, [])

  const value = useMemo(() => ({ subscribe, onResync, status }), [subscribe, onResync, status])

  return <RealtimeContext.Provider value={value}>{children}</RealtimeContext.Provider>
}

export function useRealtime() {
  const ctx = useContext(RealtimeContext)
  if (!ctx) throw new Error('useRealtime must be used within RealtimeProvider')
  return ctx
}

export function isTaskPayload(payload: Record<string, unknown>): payload is Task & Record<string, unknown> {
  return typeof payload.id === 'number' && typeof payload.title === 'string'
}
