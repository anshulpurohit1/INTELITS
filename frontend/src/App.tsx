import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/authStore'
import Login from './pages/Login'
import UserDashboard from './pages/dashboards/UserDashboard'
import { AgentDashboard } from './pages/dashboards/AgentDashboard'
import { ManagerDashboard } from './pages/dashboards/ManagerDashboard'
import AdminDashboard from './pages/AdminDashboard'
import UserManagement from './pages/UserManagement'
import TicketList from './pages/TicketList'
import TicketDetail from './pages/TicketDetail'
import CreateTicket from './pages/CreateTicket'
import KnowledgeBase from './pages/KnowledgeBase'
import MainLayout from './components/layout/MainLayout'
import ProtectedRoute from './components/ProtectedRoute'
import { Toaster } from './components/ui/Toaster'

function App() {
  const { isAuthenticated, user } = useAuthStore()

  return (
    <>
      <Routes>
      <Route path="/login" element={<Login />} />
      
      {/* Root redirect based on auth status and role */}
      <Route 
        path="/" 
        element={
          isAuthenticated && user ? (
            user.role === 'ADMIN' ? <Navigate to="/admin/dashboard" replace /> :
            user.role === 'MANAGER' ? <Navigate to="/manager/dashboard" replace /> :
            user.role === 'AGENT' ? <Navigate to="/agent/dashboard" replace /> :
            user.role === 'END_USER' ? <Navigate to="/dashboard" replace /> :
            <Navigate to="/login" replace />
          ) : (
            <Navigate to="/login" replace />
          )
        } 
      />
      
      {/* End User Dashboard */}
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute allowedRoles={['END_USER']}>
            <MainLayout>
              <UserDashboard />
            </MainLayout>
          </ProtectedRoute>
        }
      />

      {/* Agent Dashboard */}
      <Route
        path="/agent/dashboard"
        element={
          <ProtectedRoute allowedRoles={['AGENT']}>
            <MainLayout>
              <AgentDashboard />
            </MainLayout>
          </ProtectedRoute>
        }
      />

      {/* Manager Dashboard */}
      <Route
        path="/manager/dashboard"
        element={
          <ProtectedRoute allowedRoles={['MANAGER']}>
            <MainLayout>
              <ManagerDashboard />
            </MainLayout>
          </ProtectedRoute>
        }
      />

      {/* Admin Dashboard */}
      <Route
        path="/admin/dashboard"
        element={
          <ProtectedRoute allowedRoles={['ADMIN']}>
            <MainLayout>
              <AdminDashboard />
            </MainLayout>
          </ProtectedRoute>
        }
      />

      {/* Admin - User Management */}
      <Route
        path="/admin/users"
        element={
          <ProtectedRoute allowedRoles={['ADMIN', 'MANAGER']}>
            <MainLayout>
              <UserManagement />
            </MainLayout>
          </ProtectedRoute>
        }
      />

      {/* Protected ticket routes with MainLayout */}
      <Route
        path="/tickets"
        element={
          <ProtectedRoute>
            <MainLayout>
              <TicketList />
            </MainLayout>
          </ProtectedRoute>
        }
      />
      
      <Route
        path="/tickets/new"
        element={
          <ProtectedRoute>
            <MainLayout>
              <CreateTicket />
            </MainLayout>
          </ProtectedRoute>
        }
      />
      
      <Route
        path="/tickets/:id"
        element={
          <ProtectedRoute>
            <MainLayout>
              <TicketDetail />
            </MainLayout>
          </ProtectedRoute>
        }
      />

      {/* Knowledge Base */}
      <Route
        path="/kb"
        element={
          <ProtectedRoute>
            <MainLayout>
              <KnowledgeBase />
            </MainLayout>
          </ProtectedRoute>
        }
      />
      
      {/* Catch all - redirect to login */}
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
      <Toaster />
    </>
  )
}

export default App
