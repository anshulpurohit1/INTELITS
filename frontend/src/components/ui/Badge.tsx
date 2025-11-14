import * as React from 'react'
import { cn } from '../../lib/utils'

export interface BadgeProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: 'default' | 'success' | 'warning' | 'error' | 'info' | 'secondary'
}

const Badge = React.forwardRef<HTMLDivElement, BadgeProps>(
  ({ className, variant = 'default', ...props }, ref) => {
    const variants = {
      default: 'bg-gray-100 text-gray-800',
      success: 'bg-green-100 text-green-800',
      warning: 'bg-yellow-100 text-yellow-800',
      error: 'bg-red-100 text-red-800',
      info: 'bg-blue-100 text-blue-800',
      secondary: 'bg-purple-100 text-purple-800',
    }

    return (
      <div
        ref={ref}
        className={cn(
          'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold',
          variants[variant],
          className
        )}
        {...props}
      />
    )
  }
)

Badge.displayName = 'Badge'

export { Badge }

// Helper components for ticket status/priority
export const StatusBadge: React.FC<{ status: string }> = ({ status }) => {
  const variantMap: Record<string, BadgeProps['variant']> = {
    OPEN: 'info',
    IN_PROGRESS: 'warning',
    PENDING: 'warning',
    RESOLVED: 'success',
    CLOSED: 'default',
    CANCELLED: 'error',
  }

  return (
    <Badge variant={variantMap[status] || 'default'}>
      {status.replace('_', ' ')}
    </Badge>
  )
}

export const PriorityBadge: React.FC<{ priority: string }> = ({ priority }) => {
  const variantMap: Record<string, BadgeProps['variant']> = {
    LOW: 'default',
    MEDIUM: 'info',
    HIGH: 'warning',
    CRITICAL: 'error',
  }

  return (
    <Badge variant={variantMap[priority] || 'default'}>
      {priority}
    </Badge>
  )
}
