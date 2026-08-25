import { Button } from './Button'
import { cn } from '@/utils/cn'

interface PaginationProps {
  count: number
  page: number
  pageSize?: number
  onPageChange: (page: number) => void
  className?: string
}

export function Pagination({ count, page, pageSize = 20, onPageChange, className }: PaginationProps) {
  const totalPages = Math.ceil(count / pageSize)
  if (totalPages <= 1) return null

  return (
    <nav className={cn('flex items-center justify-between gap-4', className)} aria-label="Pagination">
      <p className="text-sm text-muted-foreground">
        Page {page} of {totalPages} ({count} total)
      </p>
      <div className="flex gap-2">
        <Button
          variant="outline"
          size="sm"
          disabled={page <= 1}
          onClick={() => onPageChange(page - 1)}
        >
          Previous
        </Button>
        <Button
          variant="outline"
          size="sm"
          disabled={page >= totalPages}
          onClick={() => onPageChange(page + 1)}
        >
          Next
        </Button>
      </div>
    </nav>
  )
}
