import { useState } from 'react'
import { createTask } from '@/api/tasks'
import type { TaskPriority, TaskStatus } from '@/types'
import { TASK_PRIORITIES, TASK_PRIORITY_LABELS, TASK_STATUSES, TASK_STATUS_LABELS } from '@/utils/constants'
import { getUserFacingErrorMessage } from '@/utils/errors'
import { Button } from '../common/Button'
import { Input } from '../common/Input'
import { Modal } from '../common/Modal'
import { Select } from '../common/Select'
import { Textarea } from '../common/Textarea'

interface TaskFormModalProps {
  open: boolean
  onClose: () => void
  projectId: number
  defaultStatus?: TaskStatus
  members?: { id: number; label: string }[]
  onSuccess?: () => void
}

export function TaskFormModal({
  open,
  onClose,
  projectId,
  defaultStatus = 'TODO',
  members = [],
  onSuccess,
}: TaskFormModalProps) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [status, setStatus] = useState<TaskStatus>(defaultStatus)
  const [priority, setPriority] = useState<TaskPriority>('MEDIUM')
  const [assignee, setAssignee] = useState('')
  const [dueDate, setDueDate] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [loading, setLoading] = useState(false)

  const reset = () => {
    setTitle('')
    setDescription('')
    setStatus(defaultStatus)
    setPriority('MEDIUM')
    setAssignee('')
    setDueDate('')
    setErrors({})
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setErrors({})
    try {
      await createTask({
        project: projectId,
        title,
        description,
        status,
        priority,
        assignee: assignee ? Number(assignee) : null,
        due_date: dueDate || null,
      })
      reset()
      onSuccess?.()
      onClose()
    } catch (err) {
      const { details, message } = await import('@/utils/errors').then((m) => m.extractApiError(err))
      if (details) {
        const fieldErrors: Record<string, string> = {}
        for (const [key, val] of Object.entries(details)) {
          fieldErrors[key] = Array.isArray(val) ? val[0] : val
        }
        setErrors(fieldErrors)
      } else {
        setErrors({ form: getUserFacingErrorMessage(err) || message })
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <Modal open={open} onClose={onClose} title="Create task" description="Add a new task to this project.">
      <form onSubmit={(e) => void handleSubmit(e)} className="space-y-4">
        {errors.form ? <p className="text-sm text-destructive">{errors.form}</p> : null}
        <Input label="Title" value={title} onChange={(e) => setTitle(e.target.value)} error={errors.title} required />
        <Textarea label="Description" value={description} onChange={(e) => setDescription(e.target.value)} />
        <div className="grid grid-cols-2 gap-4">
          <Select
            label="Status"
            value={status}
            onChange={(e) => setStatus(e.target.value as TaskStatus)}
            options={TASK_STATUSES.map((s) => ({ value: s, label: TASK_STATUS_LABELS[s] }))}
          />
          <Select
            label="Priority"
            value={priority}
            onChange={(e) => setPriority(e.target.value as TaskPriority)}
            options={TASK_PRIORITIES.map((p) => ({ value: p, label: TASK_PRIORITY_LABELS[p] }))}
          />
        </div>
        {members.length > 0 ? (
          <Select
            label="Assignee"
            value={assignee}
            onChange={(e) => setAssignee(e.target.value)}
            options={[{ value: '', label: 'Unassigned' }, ...members.map((m) => ({ value: m.id.toString(), label: m.label }))]}
          />
        ) : null}
        <Input label="Due date" type="date" value={dueDate} onChange={(e) => setDueDate(e.target.value)} />
        <div className="flex justify-end gap-3 pt-2">
          <Button type="button" variant="outline" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" isLoading={loading}>
            Create task
          </Button>
        </div>
      </form>
    </Modal>
  )
}
