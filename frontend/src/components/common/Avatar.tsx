import { cn } from '@/utils/cn'
import { getInitials } from '@/utils/format'

interface AvatarProps {
  firstName: string
  lastName: string
  size?: 'sm' | 'md' | 'lg'
  className?: string
}

const sizes = {
  sm: 'h-6 w-6 text-[10px]',
  md: 'h-8 w-8 text-xs',
  lg: 'h-10 w-10 text-sm',
}

export function Avatar({ firstName, lastName, size = 'md', className }: AvatarProps) {
  return (
    <span
      className={cn(
        'inline-flex items-center justify-center rounded-full bg-secondary font-medium text-secondary-foreground',
        sizes[size],
        className,
      )}
      aria-hidden="true"
    >
      {getInitials(firstName, lastName)}
    </span>
  )
}
