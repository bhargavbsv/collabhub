# CollabHub Frontend

Production-quality React frontend for CollabHub — a real-time collaborative workspace.

## Prerequisites

- Node.js 20+
- CollabHub backend running at `http://localhost:8000`
- Redis (for WebSocket real-time features)

## Installation

```bash
cd frontend
npm install
cp .env.example .env
```

## Environment variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_BASE_URL` | REST API base URL | `http://localhost:8000/api/v1` |
| `VITE_WS_BASE_URL` | WebSocket base URL | `ws://localhost:8000` |

## Development

```bash
npm run dev
```

The dev server runs at `http://localhost:5173` with API/WebSocket proxy to the backend.

## Production build

```bash
npm run build
npm run preview
```

## Testing

```bash
npm run test
npm run lint
```

## Architecture

```
src/
├── api/           # Axios API modules (auth, workspaces, tasks, etc.)
├── components/    # UI components by domain
├── hooks/         # Shared hooks (WebSocket, debounce, toast)
├── layouts/       # App shell (via components/layout)
├── pages/         # Route-level pages
├── router/        # React Router config + guards
├── stores/        # Zustand global state
├── types/         # TypeScript API types
└── utils/         # Helpers (errors, format, permissions)
```

## Routes

| Route | Access | Description |
|-------|--------|-------------|
| `/` | Public | Landing page |
| `/login` | Public | Sign in |
| `/register` | Public | Create account |
| `/dashboard` | Protected | Activity overview |
| `/workspaces` | Protected | Workspace list |
| `/workspaces/:id` | Protected | Workspace detail |
| `/workspaces/:id/projects/:projectId` | Protected | Task board |
| `/tasks/:id` | Protected | Task detail + comments |
| `/notifications` | Protected | Notification center |
| `/profile` | Protected | Read-only profile |
| `/settings` | Protected | Theme + logout |

## Authentication flow

1. Register/login calls `/api/v1/auth/register/` or `/login/`
2. Access token stored in memory (Zustand + Axios interceptor)
3. Refresh token stored in `localStorage` (`collabhub_refresh_token`)
4. On app init, refresh token is used to restore session via `/auth/refresh/` + `/auth/me/`
5. Axios interceptor refreshes expired access tokens and retries once
6. Logout blacklists refresh token via `/auth/logout/`

## WebSocket flow

1. When a workspace is selected, connect to `ws/workspaces/{id}/?token={jwt}`
2. JWT passed as query parameter per backend Channels implementation
3. Events arrive as `{ type, payload }` (e.g. `task.updated`, `notification.created`)
4. `RealtimeProvider` dispatches events to subscribers
5. Reconnection uses exponential backoff (max 8 retries)

## Real-time UI strategy

- REST APIs remain source of truth
- WebSocket events patch local UI state (tasks, comments, notifications, activity)
- No fake intervals or simulated updates

## Design system

Salt & Pepper visual language using Tailwind CSS v4:

- Light: warm off-white backgrounds, charcoal text
- Dark: near-black surfaces, light foreground
- Semantic tokens: `background`, `foreground`, `muted`, `border`, `card`, `primary`, etc.
- Theme persisted via Zustand (`light` / `dark` / `system`)

## State management

| Store | Responsibility |
|-------|----------------|
| `authStore` | User, auth status, login/logout |
| `uiStore` | Theme, sidebar, toasts |
| `workspaceStore` | Current workspace, workspace list cache |
| `notificationStore` | Notifications, unread count |

Local component state is used for forms, modals, and transient UI.

## Backend integration

All flows use the real Django REST API and Channels WebSocket backend. No mock data in production paths.

CORS is pre-configured for `http://localhost:5173` in backend development settings.
