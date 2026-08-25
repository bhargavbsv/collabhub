import type { AxiosError } from 'axios'
import type { ApiErrorBody } from '@/types'

export function extractApiError(error: unknown): {
  message: string
  details?: Record<string, string | string[]>
  code?: string
} {
  if (isAxiosError(error) && error.response?.data) {
    const data = error.response.data as ApiErrorBody
    if (data.error) {
      return {
        message: data.error.message,
        details: data.error.details,
        code: data.error.code,
      }
    }
  }

  if (error instanceof Error) {
    return { message: error.message }
  }

  return { message: 'An unexpected error occurred.' }
}

export function getFieldErrors(
  details: Record<string, string | string[]> | undefined,
  field: string,
): string | undefined {
  if (!details) return undefined
  const value = details[field]
  if (!value) return undefined
  return Array.isArray(value) ? value[0] : value
}

function isAxiosError(error: unknown): error is AxiosError {
  return typeof error === 'object' && error !== null && 'isAxiosError' in error
}

export function getUserFacingErrorMessage(error: unknown): string {
  const { message, code } = extractApiError(error)

  if (code === 'authentication_failed') {
    return 'Invalid email or password.'
  }
  if (code === 'permission_denied') {
    return 'You do not have permission to perform this action.'
  }
  if (code === 'not_found') {
    return 'Resource not found.'
  }
  if (code === 'throttled') {
    return 'Too many requests. Please try again later.'
  }

  return message
}
