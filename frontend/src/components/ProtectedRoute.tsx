import { Navigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { UserRole } from '../types'

interface ProtectedRouteProps {
  children: React.ReactNode
  allowedRoles?: UserRole[]
}

export default function ProtectedRoute({ children, allowedRoles }: ProtectedRouteProps) {
  const { user, isAuthenticated } = useAuthStore()

  // Not authenticated - redirect to login
  if (!isAuthenticated || !user) {
    return <Navigate to="/login" replace />
  }

  // Check role-based access
  if (allowedRoles && allowedRoles.length > 0) {
    if (!allowedRoles.includes(user.role as UserRole)) {
      // Unauthorized - redirect to their appropriate dashboard
      switch (user.role) {
        case 'ADMIN':
          return <Navigate to="/admin/dashboard" replace />
        case 'MANAGER':
          return <Navigate to="/manager/dashboard" replace />
        case 'AGENT':
          return <Navigate to="/agent/dashboard" replace />
        case 'END_USER':
          return <Navigate to="/dashboard" replace />
        default:
          return <Navigate to="/login" replace />
      }
    }
  }

  return <>{children}</>
}
