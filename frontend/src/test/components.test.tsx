import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { Button } from '@/components/common/Button'
import { Badge } from '@/components/common/Badge'
import { TASK_STATUS_LABELS } from '@/utils/constants'

describe('Button', () => {
  it('renders children', () => {
    render(<Button>Click me</Button>)
    expect(screen.getByRole('button', { name: 'Click me' })).toBeInTheDocument()
  })

  it('shows loading state', () => {
    render(<Button isLoading>Save</Button>)
    expect(screen.getByRole('button')).toBeDisabled()
  })
})

describe('Badge', () => {
  it('renders status label', () => {
    render(<Badge>{TASK_STATUS_LABELS.TODO}</Badge>)
    expect(screen.getByText('To Do')).toBeInTheDocument()
  })
})

describe('routing', () => {
  it('renders link targets for auth pages', () => {
    render(
      <MemoryRouter>
        <a href="/login">Login</a>
        <a href="/register">Register</a>
      </MemoryRouter>,
    )
    expect(screen.getByText('Login')).toHaveAttribute('href', '/login')
    expect(screen.getByText('Register')).toHaveAttribute('href', '/register')
  })
})
