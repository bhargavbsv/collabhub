import { Link } from 'react-router-dom'
import { useState } from 'react'
import { useAuthStore } from '@/stores/authStore'
import { Button } from '@/components/common/Button'

export default function LandingPage() {
  const { isAuthenticated, isInitialized } = useAuthStore()

  if (isInitialized && isAuthenticated) {
    return (
      <div className="min-h-screen bg-background">
        <LandingContent showDashboardCta />
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      <LandingContent />
    </div>
  )
}

function LandingContent({ showDashboardCta }: { showDashboardCta?: boolean }) {
  const [mobileOpen, setMobileOpen] = useState(false)

  return (
    <>
      <nav className="sticky top-0 z-50 border-b border-border bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/80">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4">
          <Link to="/" className="flex items-center gap-2 font-semibold">
            <span className="flex h-8 w-8 items-center justify-center rounded-md bg-primary text-primary-foreground text-sm">CH</span>
            CollabHub
          </Link>
          <div className="hidden items-center gap-6 md:flex">
            <a href="#features" className="text-sm text-muted-foreground hover:text-foreground">Features</a>
            <a href="#workflow" className="text-sm text-muted-foreground hover:text-foreground">How it works</a>
            {showDashboardCta ? (
              <Link to="/dashboard"><Button>Go to Dashboard</Button></Link>
            ) : (
              <>
                <Link to="/login"><Button variant="ghost">Log In</Button></Link>
                <Link to="/register"><Button>Get Started</Button></Link>
              </>
            )}
          </div>
          <button
            type="button"
            className="inline-flex h-10 w-10 items-center justify-center rounded-md border border-border md:hidden"
            onClick={() => setMobileOpen(!mobileOpen)}
            aria-label="Open navigation menu"
            aria-expanded={mobileOpen}
          >
            ☰
          </button>
        </div>
        {mobileOpen ? (
          <div className="border-t border-border bg-background px-4 py-4 md:hidden">
            <div className="flex flex-col gap-3">
              <a href="#features" className="text-sm" onClick={() => setMobileOpen(false)}>Features</a>
              <a href="#workflow" className="text-sm" onClick={() => setMobileOpen(false)}>How it works</a>
              {showDashboardCta ? (
                <Link to="/dashboard" onClick={() => setMobileOpen(false)}><Button className="w-full">Go to Dashboard</Button></Link>
              ) : (
                <>
                  <Link to="/login" onClick={() => setMobileOpen(false)}><Button variant="outline" className="w-full">Log In</Button></Link>
                  <Link to="/register" onClick={() => setMobileOpen(false)}><Button className="w-full">Get Started</Button></Link>
                </>
              )}
            </div>
          </div>
        ) : null}
      </nav>

      <section className="mx-auto max-w-6xl px-4 py-20 md:py-28 animate-fade-in">
        <div className="grid items-center gap-12 lg:grid-cols-2">
          <div className="animate-slide-up">
            <p className="text-sm font-medium uppercase tracking-widest text-muted-foreground">Real-time collaboration</p>
            <h1 className="mt-4 text-4xl font-bold tracking-tight text-foreground md:text-5xl lg:text-6xl">
              Work together.<br />Stay in sync.
            </h1>
            <p className="mt-6 max-w-lg text-lg text-muted-foreground">
              A real-time collaborative workspace for teams to manage projects, tasks, discussions, and team activity in one place.
            </p>
            <div className="mt-8 flex flex-wrap gap-4">
              {showDashboardCta ? (
                <Link to="/dashboard"><Button size="lg">Go to Dashboard</Button></Link>
              ) : (
                <>
                  <Link to="/register"><Button size="lg">Get Started</Button></Link>
                  <Link to="/login"><Button size="lg" variant="outline">Log In</Button></Link>
                </>
              )}
            </div>
          </div>
          <ProductPreview />
        </div>
      </section>

      <section id="features" className="border-t border-border bg-secondary/30 py-20">
        <div className="mx-auto max-w-6xl px-4">
          <h2 className="text-center text-3xl font-bold">Built for modern teams</h2>
          <p className="mx-auto mt-4 max-w-2xl text-center text-muted-foreground">
            Everything you need to plan, track, and collaborate — without switching tools.
          </p>
          <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {features.map((f, i) => (
              <div key={f.title} className="rounded-xl border border-border bg-card p-6 animate-slide-up" style={{ animationDelay: `${i * 80}ms` }}>
                <span className="text-2xl">{f.icon}</span>
                <h3 className="mt-4 font-semibold">{f.title}</h3>
                <p className="mt-2 text-sm text-muted-foreground">{f.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="workflow" className="py-20">
        <div className="mx-auto max-w-6xl px-4">
          <h2 className="text-center text-3xl font-bold">Simple workflow</h2>
          <div className="mt-12 grid gap-8 md:grid-cols-4">
            {workflow.map((step, i) => (
              <div key={step.title} className="text-center">
                <div className="mx-auto flex h-10 w-10 items-center justify-center rounded-full bg-primary text-primary-foreground font-semibold">{i + 1}</div>
                <h3 className="mt-4 font-semibold">{step.title}</h3>
                <p className="mt-2 text-sm text-muted-foreground">{step.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="border-t border-border bg-primary py-16 text-primary-foreground">
        <div className="mx-auto max-w-6xl px-4 text-center">
          <h2 className="text-3xl font-bold">Ready to collaborate?</h2>
          <p className="mt-4 text-primary-foreground/80">Join CollabHub and bring your team together.</p>
          <div className="mt-8">
            {showDashboardCta ? (
              <Link to="/dashboard"><Button size="lg" variant="secondary">Open Dashboard</Button></Link>
            ) : (
              <Link to="/register"><Button size="lg" variant="secondary">Create free account</Button></Link>
            )}
          </div>
        </div>
      </section>

      <footer className="border-t border-border py-8">
        <div className="mx-auto max-w-6xl px-4 flex flex-col items-center justify-between gap-4 md:flex-row">
          <p className="text-sm text-muted-foreground">© {new Date().getFullYear()} CollabHub. All rights reserved.</p>
          <div className="flex gap-6 text-sm text-muted-foreground">
            <Link to="/login" className="hover:text-foreground">Log In</Link>
            <Link to="/register" className="hover:text-foreground">Sign Up</Link>
          </div>
        </div>
      </footer>
    </>
  )
}

function ProductPreview() {
  return (
    <div className="relative animate-slide-up rounded-xl border border-border bg-card p-4 shadow-2xl" style={{ animationDelay: '150ms' }}>
      <div className="flex gap-3 border-b border-border pb-3">
        <div className="h-3 w-3 rounded-full bg-border" />
        <div className="h-3 w-3 rounded-full bg-border" />
        <div className="h-3 w-3 rounded-full bg-border" />
      </div>
      <div className="mt-4 grid grid-cols-4 gap-2">
        {['To Do', 'In Progress', 'Review', 'Done'].map((col) => (
          <div key={col} className="rounded-lg bg-secondary/50 p-2">
            <p className="text-[10px] font-medium text-muted-foreground">{col}</p>
            <div className="mt-2 space-y-1.5">
              {[1, 2].map((n) => (
                <div key={n} className="rounded border border-border bg-card p-2 text-[10px]">
                  <div className="h-1.5 w-3/4 rounded bg-foreground/20" />
                  <div className="mt-1.5 h-1 w-1/2 rounded bg-muted-foreground/30" />
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
      <div className="mt-4 flex items-center gap-2 rounded-lg border border-border bg-secondary/30 px-3 py-2">
        <span className="h-2 w-2 rounded-full bg-success animate-pulse" />
        <span className="text-xs text-muted-foreground">Sarah moved Task #12 to In Progress</span>
      </div>
    </div>
  )
}

const features = [
  { icon: '▣', title: 'Workspaces', description: 'Organize teams with role-based access control and workspace isolation.' },
  { icon: '◫', title: 'Projects & Tasks', description: 'Kanban-style boards with priorities, assignments, and due dates.' },
  { icon: '◉', title: 'Real-time updates', description: 'WebSocket-powered live sync across tasks, comments, and activity.' },
  { icon: '💬', title: 'Discussions', description: 'Threaded comments on tasks with moderation support.' },
  { icon: '🔔', title: 'Notifications', description: 'Stay informed with in-app notifications and unread badges.' },
  { icon: '📋', title: 'Activity timeline', description: 'Immutable audit trail of everything happening in your workspace.' },
]

const workflow = [
  { title: 'Create workspace', description: 'Set up your team space with members and roles.' },
  { title: 'Add projects', description: 'Organize work into projects with unique keys.' },
  { title: 'Track tasks', description: 'Create, assign, and move tasks through your workflow.' },
  { title: 'Collaborate live', description: 'Comments and updates sync instantly across the team.' },
]
