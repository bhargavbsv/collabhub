import { PageContainer } from '@/components/layout/AppShell'
import { useAuthStore } from '@/stores/authStore'
import { Avatar } from '@/components/common/Avatar'
import { Card, CardDescription, CardTitle } from '@/components/common/Card'
import { formatDateTime, getUserDisplayName } from '@/utils/format'

export default function ProfilePage() {
  const user = useAuthStore((s) => s.user)

  if (!user) return null

  return (
    <PageContainer className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Profile</h1>
        <p className="text-muted-foreground">Your account information</p>
      </div>

      <Card className="max-w-lg">
        <div className="flex items-center gap-4">
          <Avatar firstName={user.first_name} lastName={user.last_name} size="lg" />
          <div>
            <CardTitle>{getUserDisplayName(user)}</CardTitle>
            <CardDescription>{user.email}</CardDescription>
          </div>
        </div>

        <dl className="mt-6 space-y-4">
          <div>
            <dt className="text-xs font-medium text-muted-foreground">First name</dt>
            <dd className="text-sm">{user.first_name}</dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-muted-foreground">Last name</dt>
            <dd className="text-sm">{user.last_name}</dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-muted-foreground">Email</dt>
            <dd className="text-sm">{user.email}</dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-muted-foreground">Member since</dt>
            <dd className="text-sm">{formatDateTime(user.date_joined)}</dd>
          </div>
        </dl>
      </Card>
    </PageContainer>
  )
}
