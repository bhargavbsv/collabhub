import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'
import { Button } from '@/components/common/Button'
import { Input } from '@/components/common/Input'
import { extractApiError, getFieldErrors, getUserFacingErrorMessage } from '@/utils/errors'

export default function RegisterPage() {
  const navigate = useNavigate()
  const { register, isAuthenticated, isLoading, isInitialized } = useAuthStore()
  const [form, setForm] = useState({
    first_name: '',
    last_name: '',
    email: '',
    password: '',
    password_confirm: '',
  })
  const [errors, setErrors] = useState<Record<string, string>>({})

  if (isInitialized && isAuthenticated) {
    return <Navigate to="/dashboard" replace />
  }

  const update = (field: string, value: string) => setForm((f) => ({ ...f, [field]: value }))

  const validate = () => {
    const next: Record<string, string> = {}
    if (!form.first_name.trim()) next.first_name = 'First name is required.'
    if (!form.last_name.trim()) next.last_name = 'Last name is required.'
    if (!form.email.trim()) next.email = 'Email is required.'
    if (form.password.length < 8) next.password = 'Password must be at least 8 characters.'
    if (form.password !== form.password_confirm) next.password_confirm = 'Passwords do not match.'
    setErrors(next)
    return Object.keys(next).length === 0
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!validate()) return
    setErrors({})
    try {
      await register({
        ...form,
        email: form.email.trim().toLowerCase(),
      })
      navigate('/dashboard')
    } catch (err) {
      const { details, message } = extractApiError(err)
      if (details) {
        const fieldErrors: Record<string, string> = {}
        for (const key of ['first_name', 'last_name', 'email', 'password', 'password_confirm']) {
          const fe = getFieldErrors(details, key)
          if (fe) fieldErrors[key] = fe
        }
        setErrors(fieldErrors.form ? fieldErrors : { ...fieldErrors, form: message })
      } else {
        setErrors({ form: getUserFacingErrorMessage(err) })
      }
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background px-4 py-8">
      <div className="w-full max-w-md animate-slide-up">
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2 font-semibold text-lg">
            <span className="flex h-8 w-8 items-center justify-center rounded-md bg-primary text-primary-foreground text-sm">CH</span>
            CollabHub
          </Link>
          <h1 className="mt-6 text-2xl font-bold">Create your account</h1>
          <p className="mt-2 text-sm text-muted-foreground">Start collaborating with your team</p>
        </div>

        <form onSubmit={(e) => void handleSubmit(e)} className="rounded-xl border border-border bg-card p-6 shadow-sm space-y-4">
          {errors.form ? <p className="text-sm text-destructive" role="alert">{errors.form}</p> : null}
          <div className="grid grid-cols-2 gap-4">
            <Input label="First name" value={form.first_name} onChange={(e) => update('first_name', e.target.value)} error={errors.first_name} required />
            <Input label="Last name" value={form.last_name} onChange={(e) => update('last_name', e.target.value)} error={errors.last_name} required />
          </div>
          <Input label="Email" type="email" value={form.email} onChange={(e) => update('email', e.target.value)} error={errors.email} required autoComplete="email" />
          <Input label="Password" type="password" value={form.password} onChange={(e) => update('password', e.target.value)} error={errors.password} hint="At least 8 characters" required autoComplete="new-password" />
          <Input label="Confirm password" type="password" value={form.password_confirm} onChange={(e) => update('password_confirm', e.target.value)} error={errors.password_confirm} required autoComplete="new-password" />
          <Button type="submit" className="w-full" isLoading={isLoading}>Create account</Button>
        </form>

        <p className="mt-6 text-center text-sm text-muted-foreground">
          Already have an account?{' '}
          <Link to="/login" className="font-medium text-foreground hover:underline">Sign in</Link>
        </p>
      </div>
    </div>
  )
}
