import { useCallback, useEffect, useRef, useState } from 'react'
import { getAccessToken, getRefreshedAccessToken, getWebSocketUrl } from '@/api/client'
import { WS_RECONNECT_BASE_MS, WS_RECONNECT_MAX } from '@/utils/constants'
import type { WebSocketEvent } from '@/types'

export type ConnectionStatus =
  | 'connecting'
  | 'connected'
  | 'reconnecting'
  | 'disconnected'
  | 'error'

interface UseWebSocketOptions {
  workspaceId: number | null
  onEvent?: (event: WebSocketEvent) => void
  onReconnect?: () => void
  enabled?: boolean
}

export function useWebSocket({
  workspaceId,
  onEvent,
  onReconnect,
  enabled = true,
}: UseWebSocketOptions) {
  const [status, setStatus] = useState<ConnectionStatus>('disconnected')
  const wsRef = useRef<WebSocket | null>(null)
  const retriesRef = useRef(0)
  const authRetryRef = useRef(false)
  const enabledRef = useRef(enabled)
  const workspaceIdRef = useRef(workspaceId)
  const onEventRef = useRef(onEvent)
  const onReconnectRef = useRef(onReconnect)

  useEffect(() => {
    enabledRef.current = enabled
    workspaceIdRef.current = workspaceId
    onEventRef.current = onEvent
    onReconnectRef.current = onReconnect
  }, [enabled, workspaceId, onEvent, onReconnect])

  const disconnect = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }
    setStatus('disconnected')
  }, [])

  const connectRef = useRef<() => Promise<void>>(async () => {})

  connectRef.current = async () => {
    const activeWorkspaceId = workspaceIdRef.current
    if (!activeWorkspaceId || !enabledRef.current) return

    let token = getAccessToken()
    if (!token) {
      token = await getRefreshedAccessToken()
    }
    if (!token) {
      setStatus('error')
      window.dispatchEvent(new CustomEvent('auth:logout'))
      return
    }

    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }

    setStatus((prev) => (prev === 'connected' ? 'reconnecting' : 'connecting'))

    const url = getWebSocketUrl(activeWorkspaceId, token)
    const ws = new WebSocket(url)
    wsRef.current = ws

    ws.onopen = () => {
      const wasReconnecting = retriesRef.current > 0 || authRetryRef.current
      setStatus('connected')
      retriesRef.current = 0
      authRetryRef.current = false
      if (wasReconnecting) {
        onReconnectRef.current?.()
      }
    }

    ws.onmessage = (message) => {
      try {
        const data = JSON.parse(message.data as string) as WebSocketEvent
        onEventRef.current?.(data)
      } catch {
        // ignore malformed messages
      }
    }

    ws.onclose = (event) => {
      wsRef.current = null

      if (event.code === 4403) {
        setStatus('error')
        return
      }

      if (event.code === 4401) {
        if (!authRetryRef.current) {
          authRetryRef.current = true
          setStatus('reconnecting')
          void getRefreshedAccessToken().then((newToken) => {
            if (newToken && enabledRef.current) {
              void connectRef.current()
            } else {
              window.dispatchEvent(new CustomEvent('auth:logout'))
              setStatus('error')
            }
          })
        } else {
          window.dispatchEvent(new CustomEvent('auth:logout'))
          setStatus('error')
        }
        return
      }

      setStatus('disconnected')

      if (retriesRef.current < WS_RECONNECT_MAX && enabledRef.current) {
        const delay = WS_RECONNECT_BASE_MS * Math.pow(2, retriesRef.current)
        retriesRef.current += 1
        setStatus('reconnecting')
        setTimeout(() => void connectRef.current(), delay)
      }
    }

    ws.onerror = () => {
      setStatus('error')
    }
  }

  const connect = useCallback(async () => {
    await connectRef.current()
  }, [])

  useEffect(() => {
    authRetryRef.current = false
    retriesRef.current = 0

    if (enabled && workspaceId) {
      void connect()
    } else {
      disconnect()
    }
    return disconnect
  }, [workspaceId, enabled, connect, disconnect])

  return { status, reconnect: connect, disconnect }
}
