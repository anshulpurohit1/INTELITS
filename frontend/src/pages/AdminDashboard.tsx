import { useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { analyticsAPI } from '../services/api'
import { useWebSocket } from '../services/websocket'
import {
  Users, Ticket, CheckCircle, Clock, TrendingUp,
  BarChart3, Activity, AlertTriangle
} from 'lucide-react'
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend
} from 'recharts'

export default function AdminDashboard() {
  const [timeRange, setTimeRange] = useState<'7d' | '30d' | '90d'>('30d')
  const ws = useWebSocket()

  // Fetch dashboard stats
  const { data: stats, isLoading: statsLoading, refetch: refetchStats } = useQuery({
    queryKey: ['dashboard-stats', timeRange],
    queryFn: async () => {
      const response = await analyticsAPI.getTicketStats()
      return response.data
    },
  })

  // WebSocket real-time updates for system-wide stats
  useEffect(() => {
    const unsubscribeCreated = ws.onTicketCreated(() => refetchStats())
    const unsubscribeUpdated = ws.onTicketUpdated(() => refetchStats())
    const unsubscribeAssigned = ws.onTicketAssigned(() => refetchStats())

    return () => {
      unsubscribeCreated()
      unsubscribeUpdated()
      unsubscribeAssigned()
    }
  }, [ws, refetchStats])

  // Fetch agent performance data
  const { data: agentPerformance, isLoading: agentsLoading } = useQuery({
    queryKey: ['agent-performance', timeRange],
    queryFn: async () => {
      const response = await analyticsAPI.getAgentPerformance()
      return response.data
    },
  })

  // Mock data for ticket volume chart (will be replaced with real data later)
  const ticketVolumeData = [
    { date: 'Nov 1', tickets: 12 },
    { date: 'Nov 3', tickets: 19 },
    { date: 'Nov 5', tickets: 15 },
    { date: 'Nov 7', tickets: 25 },
    { date: 'Nov 9', tickets: 22 },
    { date: 'Nov 11', tickets: 30 },
    { date: 'Nov 13', tickets: 28 },
  ]

  // Mock data for priority distribution
  const priorityData = [
    { name: 'Low', value: 25, color: '#10b981' },
    { name: 'Medium', value: 35, color: '#eab308' },
    { name: 'High', value: 30, color: '#f97316' },
    { name: 'Critical', value: 10, color: '#ef4444' },
  ]

  if (statsLoading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>
    )
  }

  return (
    <div className="h-full bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Admin Dashboard</h1>
          <p className="text-gray-600 mt-1">System-wide metrics and analytics</p>
        </div>

        {/* Time Range Selector */}
        <div className="bg-white rounded-lg shadow-sm p-4 mb-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Activity className="w-5 h-5 text-gray-400" />
              <span className="text-sm font-medium text-gray-700">Time Range:</span>
            </div>
            <div className="flex gap-2">
              {(['7d', '30d', '90d'] as const).map((range) => (
                <button
                  key={range}
                  onClick={() => setTimeRange(range)}
                  className={`px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
                    timeRange === range
                      ? 'bg-indigo-600 text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  {range === '7d' && 'Last 7 Days'}
                  {range === '30d' && 'Last 30 Days'}
                  {range === '90d' && 'Last 90 Days'}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* KPI Cards Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
          {/* Total Tickets Card */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-blue-100 rounded-lg">
                <Ticket className="w-6 h-6 text-blue-600" />
              </div>
              <span className="text-xs text-green-600 font-medium">+12%</span>
            </div>
            <h3 className="text-2xl font-bold text-gray-900">
              {stats?.total_tickets || 0}
            </h3>
            <p className="text-sm text-gray-600 mt-1">Total Tickets</p>
          </div>

          {/* Open Tickets Card */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-yellow-100 rounded-lg">
                <AlertTriangle className="w-6 h-6 text-yellow-600" />
              </div>
              <span className="text-xs text-yellow-600 font-medium">Active</span>
            </div>
            <h3 className="text-2xl font-bold text-gray-900">
              {stats?.open_tickets || 0}
            </h3>
            <p className="text-sm text-gray-600 mt-1">Open Tickets</p>
          </div>

          {/* Resolved Tickets Card */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-green-100 rounded-lg">
                <CheckCircle className="w-6 h-6 text-green-600" />
              </div>
              <span className="text-xs text-green-600 font-medium">+8%</span>
            </div>
            <h3 className="text-2xl font-bold text-gray-900">
              {stats?.resolved_tickets || 0}
            </h3>
            <p className="text-sm text-gray-600 mt-1">Resolved Tickets</p>
          </div>

          {/* Avg Resolution Time Card */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="p-3 bg-purple-100 rounded-lg">
                <Clock className="w-6 h-6 text-purple-600" />
              </div>
              <span className="text-xs text-green-600 font-medium">-15%</span>
            </div>
            <h3 className="text-2xl font-bold text-gray-900">
              {stats?.avg_resolution_time 
                ? `${Math.round(stats.avg_resolution_time / 60)}h` 
                : 'N/A'}
            </h3>
            <p className="text-sm text-gray-600 mt-1">Avg Resolution Time</p>
          </div>
        </div>

        {/* Charts Section */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Ticket Volume Chart */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Ticket Volume</h3>
              <BarChart3 className="w-5 h-5 text-gray-400" />
            </div>
            <ResponsiveContainer width="100%" height={250}>
              <AreaChart data={ticketVolumeData}>
                <defs>
                  <linearGradient id="colorTickets" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6366f1" stopOpacity={0.8}/>
                    <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                <XAxis 
                  dataKey="date" 
                  stroke="#9ca3af"
                  style={{ fontSize: '12px' }}
                />
                <YAxis 
                  stroke="#9ca3af"
                  style={{ fontSize: '12px' }}
                />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#fff',
                    border: '1px solid #e5e7eb',
                    borderRadius: '8px',
                    fontSize: '12px'
                  }}
                />
                <Area 
                  type="monotone" 
                  dataKey="tickets" 
                  stroke="#6366f1" 
                  strokeWidth={2}
                  fillOpacity={1} 
                  fill="url(#colorTickets)" 
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          {/* Priority Distribution Chart */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Priority Distribution</h3>
              <TrendingUp className="w-5 h-5 text-gray-400" />
            </div>
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie
                  data={priorityData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {priorityData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#fff',
                    border: '1px solid #e5e7eb',
                    borderRadius: '8px',
                    fontSize: '12px'
                  }}
                />
                <Legend 
                  verticalAlign="bottom" 
                  height={36}
                  iconType="circle"
                  formatter={(value) => <span style={{ fontSize: '12px' }}>{value}</span>}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Agent Performance Table */}
        <div className="bg-white rounded-lg shadow-sm p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Agent Performance</h3>
            <Users className="w-5 h-5 text-gray-400" />
          </div>
          
          {agentsLoading ? (
            <div className="text-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600 mx-auto"></div>
              <p className="text-gray-500 text-sm mt-2">Loading agents...</p>
            </div>
          ) : agentPerformance && agentPerformance.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50 border-b border-gray-200">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      Agent
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      Tickets Assigned
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      Tickets Resolved
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      Avg Resolution Time
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      Resolution Rate
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                      Status
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {agentPerformance.map((agent: any) => (
                    <tr key={agent.agent_id} className="hover:bg-gray-50">
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center">
                            <Users className="w-4 h-4 text-indigo-600" />
                          </div>
                          <div>
                            <div className="text-sm font-medium text-gray-900">
                              {agent.agent_name}
                            </div>
                            <div className="text-xs text-gray-500">
                              {agent.agent_email}
                            </div>
                          </div>
                        </div>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-900">
                        {agent.tickets_assigned || 0}
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-900">
                        {agent.tickets_resolved || 0}
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-900">
                        {agent.avg_resolution_time 
                          ? `${Math.round(agent.avg_resolution_time / 60)}h ${Math.round(agent.avg_resolution_time % 60)}m`
                          : 'N/A'}
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <div className="flex-1 bg-gray-200 rounded-full h-2">
                            <div 
                              className={`h-2 rounded-full ${
                                agent.resolution_rate >= 80 ? 'bg-green-500' : 
                                agent.resolution_rate >= 60 ? 'bg-yellow-500' : 
                                'bg-red-500'
                              }`}
                              style={{ width: `${agent.resolution_rate || 0}%` }}
                            ></div>
                          </div>
                          <span className="text-sm font-medium text-gray-700">
                            {agent.resolution_rate?.toFixed(0) || 0}%
                          </span>
                        </div>
                      </td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                          agent.is_active 
                            ? 'bg-green-100 text-green-800' 
                            : 'bg-gray-100 text-gray-800'
                        }`}>
                          {agent.is_active ? 'Active' : 'Inactive'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="text-center py-8">
              <Users className="w-12 h-12 text-gray-300 mx-auto mb-2" />
              <p className="text-gray-500">No agent performance data available</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
