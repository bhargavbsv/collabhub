import { useNavigate } from 'react-router-dom'
import { PageContainer } from '@/components/layout/AppShell'
import { useAuthStore } from '@/stores/authStore'
import { useUIStore } from '@/stores/uiStore'
import { Button } from '@/components/common/Button'
import { Card, CardDescription, CardTitle } from '@/components/common/Card'
import { Select } from '@/components/common/Select'
import { ConfirmDialog } from '@/components/common/Modal'
import { useState } from 'react'

export default function SettingsPage() {
  const navigate = useNavigate()
  const logout = useAuthStore((s) => s.logout)
  const { theme, setTheme } = useUIStore()
  const [logoutOpen, setLogoutOpen] = useState(false)

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  return (
    <PageContainer className="space-y-6 max-w-lg">
      <div>
        <h1 className="text-2xl font-bold">Settings</h1>
        <p className="text-muted-foreground">Appearance and session preferences</p>
      </div>

      <Card>
        <CardTitle>Appearance</CardTitle>
        <CardDescription className="mt-1">Choose how CollabHub looks on your device.</CardDescription>
        <div className="mt-4">
          <Select
            label="Theme"
            value={theme}
            onChange={(e) => setTheme(e.target.value as 'light' | 'dark' | 'system')}
            options={[
              { value: 'light', label: 'Light' },
              { value: 'dark', label: 'Dark' },
              { value: 'system', label: 'System' },
            ]}
          />
        </div>
      </Card>

      <Card>
        <CardTitle>Session</CardTitle>
        <CardDescription className="mt-1">Sign out of your account on this device.</CardDescription>
        <Button variant="outline" className="mt-4" onClick={() => setLogoutOpen(true)}>
          Log out
        </Button>
      </Card>

      <ConfirmDialog
        open={logoutOpen}
        onClose={() => setLogoutOpen(false)}
        onConfirm={() => void handleLogout()}
        title="Log out"
        description="You will be signed out of CollabHub on this device."
        confirmLabel="Log out"
      />
    </PageContainer>
  )
}
