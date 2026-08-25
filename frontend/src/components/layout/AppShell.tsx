import { Outlet } from 'react-router-dom'
import { useEffect } from 'react'
import { fetchWorkspaces } from '@/api/workspaces'
import { useNotificationStore } from '@/stores/notificationStore'
import { useUIStore } from '@/stores/uiStore'
import { useWorkspaceStore } from '@/stores/workspaceStore'
import { cn } from '@/utils/cn'
import { Header } from './Header'
import { Sidebar } from './Sidebar'
import { NotificationBell } from '../notification/NotificationBell'
import { RealtimeProvider } from '../realtime/RealtimeProvider'
import { ConnectionIndicator } from '../realtime/ConnectionIndicator'

export function AppShell() {
  const sidebarOpen = useUIStore((s) => s.sidebarOpen)
  const setSidebarOpen = useUIStore((s) => s.setSidebarOpen)
  const ensureCurrentWorkspace = useWorkspaceStore((s) => s.ensureCurrentWorkspace)
  const fetchUnreadCount = useNotificationStore((s) => s.fetchUnreadCount)

  useEffect(() => {
    void fetchWorkspaces().then((data) => ensureCurrentWorkspace(data.results))
    void fetchUnreadCount()
  }, [ensureCurrentWorkspace, fetchUnreadCount])

  return (
    <RealtimeProvider>
      <div className="flex h-screen overflow-hidden bg-background">
        <div className="hidden lg:flex">
          <Sidebar />
        </div>

        {sidebarOpen ? (
          <div className="fixed inset-0 z-40 lg:hidden">
            <button
              type="button"
              className="absolute inset-0 bg-black/50"
              onClick={() => setSidebarOpen(false)}
              aria-label="Close navigation menu"
            />
            <div className="relative z-50 h-full">
              <Sidebar mobile />
            </div>
          </div>
        ) : null}

        <div className="flex flex-1 flex-col overflow-hidden">
          <Header
            actions={
              <>
                <ConnectionIndicator />
                <NotificationBell />
              </>
            }
          />
          <main className="flex-1 overflow-y-auto p-4 lg:p-6">
            <Outlet />
          </main>
        </div>
      </div>
    </RealtimeProvider>
  )
}

export function PageContainer({ children, className }: { children: React.ReactNode; className?: string }) {
  return <div className={cn('mx-auto max-w-7xl', className)}>{children}</div>
}
