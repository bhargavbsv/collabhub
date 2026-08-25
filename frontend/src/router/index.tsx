import { lazy, Suspense } from 'react'
import { createBrowserRouter, Navigate } from 'react-router-dom'
import { AppShell } from '@/components/layout/AppShell'
import { ProtectedRoute, PublicRoute } from './ProtectedRoute'
import { Skeleton } from '@/components/common/Skeleton'

const LandingPage = lazy(() => import('@/pages/LandingPage'))
const LoginPage = lazy(() => import('@/pages/LoginPage'))
const RegisterPage = lazy(() => import('@/pages/RegisterPage'))
const DashboardPage = lazy(() => import('@/pages/DashboardPage'))
const WorkspacesPage = lazy(() => import('@/pages/WorkspacesPage'))
const WorkspaceDetailPage = lazy(() => import('@/pages/WorkspaceDetailPage'))
const ProjectDetailPage = lazy(() => import('@/pages/ProjectDetailPage'))
const TaskDetailPage = lazy(() => import('@/pages/TaskDetailPage'))
const ProfilePage = lazy(() => import('@/pages/ProfilePage'))
const SettingsPage = lazy(() => import('@/pages/SettingsPage'))
const NotificationsPage = lazy(() => import('@/pages/NotificationsPage'))

function Lazy({ children }: { children: React.ReactNode }) {
  return (
    <Suspense fallback={<div className="p-6"><Skeleton className="h-8 w-48" /></div>}>
      {children}
    </Suspense>
  )
}

export const router = createBrowserRouter([
  {
    path: '/',
    element: <Lazy><LandingPage /></Lazy>,
  },
  {
    path: '/login',
    element: <PublicRoute><Lazy><LoginPage /></Lazy></PublicRoute>,
  },
  {
    path: '/register',
    element: <PublicRoute><Lazy><RegisterPage /></Lazy></PublicRoute>,
  },
  {
    element: (
      <ProtectedRoute>
        <AppShell />
      </ProtectedRoute>
    ),
    children: [
      { path: '/dashboard', element: <Lazy><DashboardPage /></Lazy> },
      { path: '/workspaces', element: <Lazy><WorkspacesPage /></Lazy> },
      { path: '/workspaces/:workspaceId', element: <Lazy><WorkspaceDetailPage /></Lazy> },
      {
        path: '/workspaces/:workspaceId/projects/:projectId',
        element: <Lazy><ProjectDetailPage /></Lazy>,
      },
      { path: '/tasks/:taskId', element: <Lazy><TaskDetailPage /></Lazy> },
      { path: '/profile', element: <Lazy><ProfilePage /></Lazy> },
      { path: '/settings', element: <Lazy><SettingsPage /></Lazy> },
      { path: '/notifications', element: <Lazy><NotificationsPage /></Lazy> },
    ],
  },
  { path: '*', element: <Navigate to="/" replace /> },
])
