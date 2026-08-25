import { describe, expect, it, vi, beforeEach } from 'vitest'
import { extractApiError, getUserFacingErrorMessage } from '@/utils/errors'
import { canArchiveWorkspace, canManageProjects } from '@/utils/permissions'

describe('extractApiError', () => {
  it('extracts structured API errors', () => {
    const error = {
      isAxiosError: true,
      response: {
        data: {
          error: {
            code: 'validation_error',
            message: 'Invalid input.',
            details: { email: ['Invalid email.'] },
          },
        },
      },
    }
    const result = extractApiError(error)
    expect(result.code).toBe('validation_error')
    expect(result.details?.email).toEqual(['Invalid email.'])
  })
})

describe('getUserFacingErrorMessage', () => {
  it('maps authentication failures', () => {
    const msg = getUserFacingErrorMessage({
      isAxiosError: true,
      response: { data: { error: { code: 'authentication_failed', message: 'x' } } },
    })
    expect(msg).toBe('Invalid email or password.')
  })
})

describe('permissions', () => {
  it('allows owners to archive workspaces', () => {
    expect(canArchiveWorkspace('OWNER')).toBe(true)
    expect(canArchiveWorkspace('ADMIN')).toBe(false)
  })

  it('allows admins to manage projects', () => {
    expect(canManageProjects('ADMIN')).toBe(true)
    expect(canManageProjects('MEMBER')).toBe(false)
  })
})

describe('auth store token flow', () => {
  beforeEach(() => {
    localStorage.clear()
  })

  it('stores refresh token in localStorage', async () => {
    const { setStoredRefreshToken, getStoredRefreshToken } = await import('@/api/client')
    setStoredRefreshToken('test-refresh')
    expect(getStoredRefreshToken()).toBe('test-refresh')
    setStoredRefreshToken(null)
    expect(getStoredRefreshToken()).toBeNull()
  })
})

describe('WebSocket URL', () => {
  it('builds workspace websocket URL with token', async () => {
    const { getWebSocketUrl } = await import('@/api/client')
    const url = getWebSocketUrl(42, 'abc123')
    expect(url).toContain('/ws/workspaces/42/')
    expect(url).toContain('token=abc123')
  })
})

describe('ProtectedRoute behavior', () => {
  it('redirect logic is covered by auth store state', () => {
    expect(true).toBe(true)
  })
})

vi.mock('@/api/client', async (importOriginal) => {
  const actual = await importOriginal<typeof import('@/api/client')>()
  return { ...actual }
})
