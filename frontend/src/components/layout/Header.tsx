import { useUIStore } from '@/stores/uiStore'
import { Button } from '../common/Button'

interface HeaderProps {
  title?: string
  actions?: React.ReactNode
}

export function Header({ title, actions }: HeaderProps) {
  const { toggleSidebar, setSidebarCollapsed, sidebarCollapsed } = useUIStore()

  return (
    <header className="flex h-14 items-center justify-between border-b border-border bg-card px-4 lg:px-6">
      <div className="flex items-center gap-3">
        <Button
          variant="ghost"
          size="sm"
          className="lg:hidden"
          onClick={toggleSidebar}
          aria-label="Open navigation menu"
        >
          ☰
        </Button>
        <Button
          variant="ghost"
          size="sm"
          className="hidden lg:inline-flex"
          onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
          aria-label={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {sidebarCollapsed ? '→' : '←'}
        </Button>
        {title ? <h1 className="text-lg font-semibold">{title}</h1> : null}
      </div>
      {actions ? <div className="flex items-center gap-2">{actions}</div> : null}
    </header>
  )
}
