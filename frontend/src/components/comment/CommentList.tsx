import { useCallback, useEffect, useState } from 'react'
import { createComment, deleteComment, fetchComments, updateComment } from '@/api/comments'
import { useAuthStore } from '@/stores/authStore'
import type { Comment } from '@/types'
import { canModerateComments } from '@/utils/permissions'
import { getUserFacingErrorMessage } from '@/utils/errors'
import { formatRelativeTime, getUserDisplayName } from '@/utils/format'
import { useToast } from '@/hooks/useToast'
import { useRealtime } from '../realtime/RealtimeProvider'
import { Avatar } from '../common/Avatar'
import { Button } from '../common/Button'
import { ConfirmDialog } from '../common/Modal'
import { EmptyState } from '../common/EmptyState'
import { ListSkeleton } from '../common/Skeleton'
import { Textarea } from '../common/Textarea'
import type { WorkspaceRole } from '@/types'

interface CommentListProps {
  taskId: number
  userRole?: WorkspaceRole | null
}

export function CommentList({ taskId, userRole }: CommentListProps) {
  const user = useAuthStore((s) => s.user)
  const toast = useToast()
  const { subscribe } = useRealtime()
  const [comments, setComments] = useState<Comment[]>([])
  const [loading, setLoading] = useState(true)
  const [content, setContent] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [editingId, setEditingId] = useState<number | null>(null)
  const [editContent, setEditContent] = useState('')
  const [deleteId, setDeleteId] = useState<number | null>(null)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const data = await fetchComments(taskId)
      setComments(data.results.reverse())
    } finally {
      setLoading(false)
    }
  }, [taskId])

  useEffect(() => {
    void load()
  }, [load])

  useEffect(() => {
    return subscribe((event) => {
      if (event.type === 'comment.created' && event.payload.task === taskId) {
        const comment = event.payload as unknown as Comment
        setComments((prev) => (prev.some((c) => c.id === comment.id) ? prev : [...prev, comment]))
      }
      if (event.type === 'comment.updated' && event.payload.task === taskId) {
        const comment = event.payload as unknown as Comment
        setComments((prev) => prev.map((c) => (c.id === comment.id ? comment : c)))
      }
      if (event.type === 'comment.deleted' && event.payload.task_id === taskId) {
        setComments((prev) => prev.filter((c) => c.id !== event.payload.id))
      }
    })
  }, [subscribe, taskId])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!content.trim()) return
    setSubmitting(true)
    try {
      const comment = await createComment(taskId, content.trim())
      setComments((prev) => [...prev, comment])
      setContent('')
      toast.success('Comment added')
    } catch (err) {
      toast.error(getUserFacingErrorMessage(err))
    } finally {
      setSubmitting(false)
    }
  }

  const handleUpdate = async (commentId: number) => {
    try {
      const updated = await updateComment(taskId, commentId, editContent.trim())
      setComments((prev) => prev.map((c) => (c.id === commentId ? updated : c)))
      setEditingId(null)
      toast.success('Comment updated')
    } catch (err) {
      toast.error(getUserFacingErrorMessage(err))
    }
  }

  const handleDelete = async () => {
    if (!deleteId) return
    try {
      await deleteComment(taskId, deleteId)
      setComments((prev) => prev.filter((c) => c.id !== deleteId))
      toast.success('Comment deleted')
    } catch (err) {
      toast.error(getUserFacingErrorMessage(err))
    } finally {
      setDeleteId(null)
    }
  }

  if (loading) return <ListSkeleton count={3} />

  return (
    <div className="space-y-6">
      <form onSubmit={(e) => void handleSubmit(e)} className="space-y-3">
        <Textarea
          label="Add a comment"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Start the conversation..."
          rows={3}
        />
        <Button type="submit" size="sm" isLoading={submitting} disabled={!content.trim()}>
          Post comment
        </Button>
      </form>

      {comments.length === 0 ? (
        <EmptyState title="No comments yet" description="Start the conversation." />
      ) : (
        <ul className="space-y-4">
          {comments.map((comment) => {
            const isAuthor = user?.id === comment.author.id
            const canModerate = canModerateComments(userRole)
            const canEdit = isAuthor || canModerate
            const isEditing = editingId === comment.id

            return (
              <li key={comment.id} className="flex gap-3 rounded-lg border border-border bg-card p-4">
                <Avatar firstName={comment.author.first_name} lastName={comment.author.last_name} />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-2">
                    <div>
                      <span className="text-sm font-medium">{getUserDisplayName(comment.author)}</span>
                      <span className="ml-2 text-xs text-muted-foreground">{formatRelativeTime(comment.created_at)}</span>
                    </div>
                    {canEdit ? (
                      <div className="flex gap-1">
                        {!isEditing ? (
                          <Button variant="ghost" size="sm" onClick={() => { setEditingId(comment.id); setEditContent(comment.content) }}>
                            Edit
                          </Button>
                        ) : null}
                        <Button variant="ghost" size="sm" onClick={() => setDeleteId(comment.id)}>
                          Delete
                        </Button>
                      </div>
                    ) : null}
                  </div>
                  {isEditing ? (
                    <div className="mt-2 space-y-2">
                      <Textarea value={editContent} onChange={(e) => setEditContent(e.target.value)} rows={2} />
                      <div className="flex gap-2">
                        <Button size="sm" onClick={() => void handleUpdate(comment.id)}>Save</Button>
                        <Button size="sm" variant="outline" onClick={() => setEditingId(null)}>Cancel</Button>
                      </div>
                    </div>
                  ) : (
                    <p className="mt-2 text-sm text-foreground whitespace-pre-wrap">{comment.content}</p>
                  )}
                </div>
              </li>
            )
          })}
        </ul>
      )}

      <ConfirmDialog
        open={!!deleteId}
        onClose={() => setDeleteId(null)}
        onConfirm={() => void handleDelete()}
        title="Delete comment"
        description="This comment will be permanently removed."
        confirmLabel="Delete"
        destructive
      />
    </div>
  )
}
