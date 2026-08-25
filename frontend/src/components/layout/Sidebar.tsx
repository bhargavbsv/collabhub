import { NavLink, useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'
import { useNotificationStore } from '@/stores/notificationStore'
import { useUIStore } from '@/stores/uiStore'
import { useWorkspaceStore } from '@/stores/workspaceStore'
import { cn } from '@/utils/cn'
import { getUserDisplayName } from '@/utils/format'
import { Avatar } from '../common/Avatar'
import { Button } from '../common/Button'
import { Select } from '../common/Select'

const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: '◫' },
  { to: '/workspaces', label: 'Workspaces', icon: '▣' },
  { to: '/notifications', label: 'Notifications', icon: '◉' },
  { to: '/profile', label: 'Profile', icon: '◌' },
  { to: '/settings', label: 'Settings', icon: '⚙' },
]

interface SidebarProps {
  mobile?: boolean
}

export function Sidebar({ mobile }: SidebarProps) {
  const navigate = useNavigate()
  const user = useAuthStore((s) => s.user)
  const logout = useAuthStore((s) => s.logout)
  const workspaces = useWorkspaceStore((s) => s.workspaces)
  const currentWorkspace = useWorkspaceStore((s) => s.currentWorkspace)
  const setCurrentWorkspace = useWorkspaceStore((s) => s.setCurrentWorkspace)
  const unreadCount = useNotificationStore((s) => s.unreadCount)
  const { theme, setTheme, sidebarCollapsed, setSidebarOpen } = useUIStore()

  const handleWorkspaceChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const id = Number(e.target.value)
    const workspace = workspaces.find((w) => w.id === id)
    if (workspace) {
      setCurrentWorkspace(workspace)
      navigate(`/workspaces/${workspace.id}`)
      if (mobile) setSidebarOpen(false)
    }
  }

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  return (
    <aside
      className={cn(
        'flex h-full flex-col border-r border-border bg-sidebar text-sidebar-foreground',
        sidebarCollapsed && !mobile ? 'w-16' : 'w-64',
        mobile && 'w-72',
      )}
    >
      <div className="flex h-14 items-center border-b border-border px-4">
        <NavLink to="/dashboard" className="flex items-center gap-2 font-semibold tracking-tight">
          <span className="flex h-8 w-8 items-center justify-center rounded-md bg-primary text-primary-foreground text-sm">
            CH
          </span>
          {(!sidebarCollapsed || mobile) && <span>CollabHub</span>}
        </NavLink>
      </div>

      <div className="flex-1 overflow-y-auto p-3 space-y-4">
        {(!sidebarCollapsed || mobile) && workspaces.length > 0 ? (
          <div>
            <label className="mb-1.5 block px-2 text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Workspace
            </label>
            <Select
              aria-label="Switch workspace"
              value={currentWorkspace?.id?.toString() || ''}
              onChange={handleWorkspaceChange}
              options={workspaces.map((w) => ({ value: w.id.toString(), label: w.name }))}
              placeholder="Select workspace"
            />
          </div>
        ) : null}

        <nav className="space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={() => mobile && setSidebarOpen(false)}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors',
                  'hover:bg-secondary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary',
                  isActive ? 'bg-secondary text-foreground' : 'text-muted-foreground',
                )
              }
            >
              <span aria-hidden="true">{item.icon}</span>
              {(!sidebarCollapsed || mobile) && (
                <span className="flex-1">{item.label}</span>
              )}
              {item.to === '/notifications' && unreadCount > 0 && (!sidebarCollapsed || mobile) ? (
                <span className="rounded-full bg-primary px-1.5 py-0.5 text-[10px] text-primary-foreground">
                  {unreadCount > 99 ? '99+' : unreadCount}
                </span>
              ) : null}
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="border-t border-border p-3 space-y-2">
        {(!sidebarCollapsed || mobile) && user ? (
          <div className="flex items-center gap-3 px-2 py-2">
            <Avatar firstName={user.first_name} lastName={user.last_name} />
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-medium">{getUserDisplayName(user)}</p>
              <p className="truncate text-xs text-muted-foreground">{user.email}</p>
            </div>
          </div>
        ) : null}

        {(!sidebarCollapsed || mobile) ? (
          <Select
            aria-label="Theme"
            value={theme}
            onChange={(e) => setTheme(e.target.value as 'light' | 'dark' | 'system')}
            options={[
              { value: 'light', label: 'Light' },
              { value: 'dark', label: 'Dark' },
              { value: 'system', label: 'System' },
            ]}
          />
        ) : null}

        <Button
          variant="ghost"
          size="sm"
          className="w-full justify-start"
          onClick={handleLogout}
        >
          {(!sidebarCollapsed || mobile) ? 'Log out' : '↪'}
        </Button>
      </div>
    </aside>
  )
}
