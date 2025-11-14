import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuthStore } from '../../store/authStore'
import { api } from '../../services/api'
import { useWebSocket } from '../../services/websocket'
import { Card, CardHeader, CardTitle, CardContent } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { StatusBadge, PriorityBadge } from '../../components/ui/Badge'
import {
  Plus,
  ListTodo,
  BookOpen,
  TrendingUp
} from 'lucide-react';
import type { Ticket } from '../../types'

export default function UserDashboard() {
  const { user } = useAuthStore()
  const [tickets, setTickets] = useState<Ticket[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const ws = useWebSocket()

  useEffect(() => {
    loadMyTickets()
  }, [])

  // WebSocket real-time updates
  useEffect(() => {
    if (!user?.id) return

    const unsubscribeCreated = ws.onTicketCreated(() => {
      loadMyTickets() // Refresh when new ticket created
    })

    const unsubscribeUpdated = ws.onTicketUpdated((data: any) => {
      // Update specific ticket in list
      setTickets(prev => prev.map(ticket => 
        ticket.id === data.ticket_id
          ? { ...ticket, updated_at: new Date().toISOString() }
          : ticket
      ))
    })

    return () => {
      unsubscribeCreated()
      unsubscribeUpdated()
    }
  }, [user?.id, ws])

  const loadMyTickets = async () => {
    try {
      setError(null)
      const response = await api.get('/tickets/', {
        params: { requester: user?.id }
      })
      setTickets(response.data.results || response.data)
    } catch (error: any) {
      console.error('Failed to load tickets:', error)
      setError(error.response?.data?.detail || 'Failed to load tickets. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const stats = {
    total: tickets.length,
    open: tickets.filter(t => ['NEW', 'OPEN', 'IN_PROGRESS'].includes(t.status)).length,
    resolved: tickets.filter(t => t.status === 'RESOLVED').length,
    closed: tickets.filter(t => t.status === 'CLOSED').length,
  }

  return (
    <div className="space-y-8">
      {/* Welcome Section */}
      <div className="bg-gradient-to-r from-indigo-50 to-blue-50 rounded-xl p-6 border border-indigo-100 shadow-sm">
        <h1 className="text-3xl font-bold text-gray-900">
          Welcome back, {user?.full_name || user?.username}
        </h1>
        <p className="text-gray-600 mt-2 flex items-center gap-2">
          <TrendingUp className="w-4 h-4" />
          Here's an overview of your support tickets
        </p>
      </div>

      {/* Error Alert */}
      {error && (
        <div className="bg-red-50 border-l-4 border-red-500 p-4 rounded-lg shadow-sm">
          <div className="flex items-start">
            <div className="flex-shrink-0">
              <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3 flex-1">
              <p className="text-sm text-red-700">{error}</p>
              <button
                onClick={loadMyTickets}
                className="mt-2 text-sm font-medium text-red-600 hover:text-red-500"
              >
                Try again
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card>
          <CardContent className="pt-6">
            <div className="text-center">
              <p className="text-3xl font-bold text-indigo-600">{stats.total}</p>
              <p className="text-sm text-gray-600 mt-1">Total Tickets</p>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-6">
            <div className="text-center">
              <p className="text-3xl font-bold text-blue-600">{stats.open}</p>
              <p className="text-sm text-gray-600 mt-1">Open Tickets</p>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-6">
            <div className="text-center">
              <p className="text-3xl font-bold text-green-600">{stats.resolved}</p>
              <p className="text-sm text-gray-600 mt-1">Resolved</p>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-6">
            <div className="text-center">
              <p className="text-3xl font-bold text-gray-600">{stats.closed}</p>
              <p className="text-sm text-gray-600 mt-1">Closed</p>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Quick Actions */}
      <Card className="shadow-md">
        <CardHeader className="border-b bg-gray-50">
          <CardTitle className="text-lg font-semibold text-gray-900">Quick Actions</CardTitle>
        </CardHeader>
        <CardContent className="pt-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Link to="/tickets/new" className="group">
              <Button variant="default" className="w-full h-24 flex-col gap-2 hover:shadow-lg hover:scale-105 transition-all duration-200 bg-gradient-to-r from-indigo-600 to-blue-600">
                <Plus className="w-8 h-8" />
                <span className="font-semibold">Create New Ticket</span>
              </Button>
            </Link>
            <Link to="/tickets" className="group">
              <Button variant="outline" className="w-full h-24 flex-col gap-2 hover:shadow-lg hover:scale-105 hover:bg-gray-50 transition-all duration-200 border-2">
                <ListTodo className="w-8 h-8" />
                <span className="font-semibold">View All Tickets</span>
              </Button>
            </Link>
            <Link to="/kb" className="group">
              <Button variant="outline" className="w-full h-24 flex-col gap-2 hover:shadow-lg hover:scale-105 hover:bg-gray-50 transition-all duration-200 border-2">
                <BookOpen className="w-8 h-8" />
                <span className="font-semibold">Browse Knowledge Base</span>
              </Button>
            </Link>
          </div>
        </CardContent>
      </Card>

      {/* Recent Tickets */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Tickets</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="text-center py-8 text-gray-500">Loading...</div>
          ) : tickets.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <p>No tickets yet</p>
              <Link to="/tickets/new">
                <Button variant="link" className="mt-2">
                  Create your first ticket
                </Button>
              </Link>
            </div>
          ) : (
            <div className="space-y-3">
              {tickets.slice(0, 5).map((ticket) => (
                <Link
                  key={ticket.id}
                  to={`/tickets/${ticket.id}`}
                  className="block p-4 border rounded-lg hover:border-indigo-500 hover:shadow-md transition-all"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <span className="font-mono text-sm text-gray-600">
                          {ticket.ticket_number}
                        </span>
                        <StatusBadge status={ticket.status} />
                        <PriorityBadge priority={ticket.priority} />
                      </div>
                      <h3 className="font-semibold text-gray-900">{ticket.title}</h3>
                      <p className="text-sm text-gray-600 mt-1 line-clamp-2">
                        {ticket.description}
                      </p>
                    </div>
                    <div className="text-right text-sm text-gray-500 ml-4">
                      <p>{new Date(ticket.created_at).toLocaleDateString()}</p>
                      <p className="text-xs">{ticket.category}</p>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
