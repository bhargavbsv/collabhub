import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useDebounce } from '@/hooks/useDebounce'
import { ORDERING_OPTIONS, TASK_PRIORITIES, TASK_PRIORITY_LABELS, TASK_STATUSES, TASK_STATUS_LABELS } from '@/utils/constants'
import { Button } from '../common/Button'
import { Input } from '../common/Input'
import { Select } from '../common/Select'

interface TaskFiltersBarProps {
  members?: { id: number; label: string }[]
}

export function TaskFiltersBar({ members = [] }: TaskFiltersBarProps) {
  const [searchParams, setSearchParams] = useSearchParams()
  const [showFilters, setShowFilters] = useState(false)
  const [searchInput, setSearchInput] = useState(searchParams.get('search') || '')

  const search = searchParams.get('search') || ''
  const status = searchParams.get('status') || ''
  const priority = searchParams.get('priority') || ''
  const assignee = searchParams.get('assignee') || ''
  const ordering = searchParams.get('ordering') || 'position'

  const debouncedSearch = useDebounce(searchInput, 300)

  useEffect(() => {
    setSearchInput(search)
  }, [search])

  useEffect(() => {
    const current = searchParams.get('search') || ''
    if (debouncedSearch === current) return
    const next = new URLSearchParams(searchParams)
    if (debouncedSearch) next.set('search', debouncedSearch)
    else next.delete('search')
    setSearchParams(next, { replace: true })
  }, [debouncedSearch, searchParams, setSearchParams])

  const updateParam = (key: string, value: string) => {
    const next = new URLSearchParams(searchParams)
    if (value) next.set(key, value)
    else next.delete(key)
    setSearchParams(next)
  }

  const clearFilters = () => {
    setSearchInput('')
    setSearchParams({})
  }

  const hasFilters = status || priority || assignee || search

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-2">
        <Input
          placeholder="Search tasks..."
          value={searchInput}
          onChange={(e) => setSearchInput(e.target.value)}
          className="max-w-xs"
          aria-label="Search tasks"
        />
        <Button variant="outline" size="sm" onClick={() => setShowFilters(!showFilters)}>
          Filters {hasFilters ? '•' : ''}
        </Button>
        {hasFilters ? (
          <Button variant="ghost" size="sm" onClick={clearFilters}>
            Clear
          </Button>
        ) : null}
        <Select
          aria-label="Sort tasks"
          value={ordering}
          onChange={(e) => updateParam('ordering', e.target.value)}
          options={ORDERING_OPTIONS.map((o) => ({ value: o.value, label: o.label }))}
          className="max-w-[180px]"
        />
      </div>

      {showFilters ? (
        <div className="flex flex-wrap gap-3 rounded-lg border border-border bg-card p-4">
          <Select
            label="Status"
            value={status}
            onChange={(e) => updateParam('status', e.target.value)}
            options={[{ value: '', label: 'All statuses' }, ...TASK_STATUSES.map((s) => ({ value: s, label: TASK_STATUS_LABELS[s] }))]}
            className="min-w-[140px]"
          />
          <Select
            label="Priority"
            value={priority}
            onChange={(e) => updateParam('priority', e.target.value)}
            options={[{ value: '', label: 'All priorities' }, ...TASK_PRIORITIES.map((p) => ({ value: p, label: TASK_PRIORITY_LABELS[p] }))]}
            className="min-w-[140px]"
          />
          {members.length > 0 ? (
            <Select
              label="Assignee"
              value={assignee}
              onChange={(e) => updateParam('assignee', e.target.value)}
              options={[{ value: '', label: 'Anyone' }, ...members.map((m) => ({ value: m.id.toString(), label: m.label }))]}
              className="min-w-[160px]"
            />
          ) : null}
        </div>
      ) : null}
    </div>
  )
}
