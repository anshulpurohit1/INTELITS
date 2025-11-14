import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../../store/authStore'
import { 
  LayoutDashboard, 
  Ticket, 
  Users, 
  TrendingUp, 
  BookOpen, 
  Settings, 
  Plus, 
  Bell
} from 'lucide-react'

interface MainLayoutProps {
  children: React.ReactNode
}

export default function MainLayout({ children }: MainLayoutProps) {
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const getNavigationItems = () => {
    const role = user?.role

    if (role === 'ADMIN') {
      return [
        { name: 'Dashboard', path: '/admin/dashboard', icon: LayoutDashboard },
        { name: 'Tickets', path: '/tickets', icon: Ticket },
        { name: 'Users', path: '/admin/users', icon: Users },
        { name: 'Analytics', path: '/admin/analytics', icon: TrendingUp },
        { name: 'Knowledge Base', path: '/kb', icon: BookOpen },
        { name: 'Settings', path: '/admin/settings', icon: Settings },
      ]
    }

    if (role === 'MANAGER') {
      return [
        { name: 'Dashboard', path: '/manager/dashboard', icon: LayoutDashboard },
        { name: 'Tickets', path: '/tickets', icon: Ticket },
        { name: 'Team', path: '/manager/team', icon: Users },
        { name: 'Analytics', path: '/manager/analytics', icon: TrendingUp },
        { name: 'Knowledge Base', path: '/kb', icon: BookOpen },
      ]
    }

    if (role === 'AGENT') {
      return [
        { name: 'My Queue', path: '/agent/dashboard', icon: LayoutDashboard },
        { name: 'All Tickets', path: '/tickets', icon: Ticket },
        { name: 'Knowledge Base', path: '/kb', icon: BookOpen },
      ]
    }

    // END_USER
    return [
      { name: 'My Tickets', path: '/dashboard', icon: LayoutDashboard },
      { name: 'Create Ticket', path: '/tickets/new', icon: Plus },
      { name: 'Knowledge Base', path: '/kb', icon: BookOpen },
    ]
  }

  return (
    <div className="flex h-screen bg-gray-100">
      {/* Sidebar */}
      <aside
        className={`${
          sidebarOpen ? 'w-64' : 'w-20'
        } bg-indigo-900 text-white transition-all duration-300 flex flex-col`}
      >
        {/* Logo */}
        <div className="p-4 flex items-center justify-between border-b border-indigo-800">
          {sidebarOpen ? (
            <h1 className="text-xl font-bold">IT Support</h1>
          ) : (
            <span className="text-2xl">🎫</span>
          )}
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-1 rounded hover:bg-indigo-800"
          >
            {sidebarOpen ? '◀' : '▶'}
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-4 space-y-2">
          {getNavigationItems().map((item) => {
            const IconComponent = item.icon;
            return (
              <Link
                key={item.path}
                to={item.path}
                className="flex items-center gap-3 px-3 py-2 rounded-lg hover:bg-indigo-800 transition-colors"
              >
                <IconComponent className="w-5 h-5" />
                {sidebarOpen && <span>{item.name}</span>}
              </Link>
            );
          })}
        </nav>

        {/* User Section */}
        <div className="p-4 border-t border-indigo-800">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-indigo-600 rounded-full flex items-center justify-center">
              {user?.full_name?.[0] || user?.username?.[0] || 'U'}
            </div>
            {sidebarOpen && (
              <div className="flex-1">
                <p className="font-semibold text-sm">{user?.full_name || user?.username}</p>
                <p className="text-xs text-indigo-300">{user?.role}</p>
              </div>
            )}
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-semibold text-gray-800">
              {getNavigationItems().find((item) => window.location.pathname.startsWith(item.path))?.name || 'Dashboard'}
            </h2>
          </div>
          
          <div className="flex items-center gap-4">
            {/* Notifications */}
            <button className="p-2 text-gray-600 hover:bg-gray-100 rounded-lg relative">
              <Bell className="w-5 h-5" />
              <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
            </button>

            {/* User Menu */}
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-600">
                {user?.full_name || user?.username}
              </span>
              <button
                onClick={handleLogout}
                className="px-4 py-2 text-sm text-red-600 hover:bg-red-50 rounded-lg transition-colors"
              >
                Logout
              </button>
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-y-auto p-6">
          {children}
        </main>
      </div>
    </div>
  )
}
