import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../../services/api';
import { useWebSocket } from '../../services/websocket';
import { Ticket, User } from '../../types';
import { Card } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { StatusBadge, PriorityBadge } from '../../components/ui/Badge';

interface TeamStats {
  totalTickets: number;
  activeTickets: number;
  resolvedToday: number;
  slaBreaches: number;
  unassigned: number;
}

interface AgentWorkload {
  agent: User;
  activeTickets: number;
  resolvedToday: number;
  avgResolutionTime: number;
}

export const ManagerDashboard: React.FC = () => {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [agents, setAgents] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const ws = useWebSocket();

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        
        // Fetch all tickets for the team
        const ticketsResponse = await api.get('/tickets/', {
          params: {
            ordering: '-created_at',
            limit: 50
          }
        });
        setTickets(ticketsResponse.data.results || ticketsResponse.data);

        // Fetch all agents
        const usersResponse = await api.get('/users/', {
          params: {
            role: 'AGENT',
            is_active: true
          }
        });
        setAgents(usersResponse.data.results || usersResponse.data);
      } catch (error) {
        console.error('Failed to fetch data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  // WebSocket real-time updates
  useEffect(() => {
    const refreshData = async () => {
      try {
        const ticketsResponse = await api.get('/tickets/', {
          params: { ordering: '-created_at', limit: 50 }
        });
        setTickets(ticketsResponse.data.results || ticketsResponse.data);
      } catch (error) {
        console.error('Failed to refresh data:', error);
      }
    };

    const unsubscribeCreated = ws.onTicketCreated(() => refreshData());
    const unsubscribeUpdated = ws.onTicketUpdated(() => refreshData());
    const unsubscribeAssigned = ws.onTicketAssigned(() => refreshData());
    const unsubscribeSLA = ws.onSLAWarning(() => refreshData());

    return () => {
      unsubscribeCreated();
      unsubscribeUpdated();
      unsubscribeAssigned();
      unsubscribeSLA();
    };
  }, [ws]);

  // Calculate team stats
  const teamStats: TeamStats = {
    totalTickets: tickets.length,
    activeTickets: tickets.filter((t: Ticket) => ['NEW', 'OPEN', 'IN_PROGRESS'].includes(t.status)).length,
    resolvedToday: tickets.filter((t: Ticket) => {
      if (t.status !== 'RESOLVED') return false;
      const today = new Date().toDateString();
      return new Date(t.updated_at).toDateString() === today;
    }).length,
    slaBreaches: tickets.filter((t: Ticket) => {
      if (!t.sla_breach_time || t.status === 'RESOLVED' || t.status === 'CLOSED') return false;
      return new Date(t.sla_breach_time) < new Date();
    }).length,
    unassigned: tickets.filter((t: Ticket) => !t.assigned_agent && ['NEW', 'OPEN'].includes(t.status)).length
  };

  // Calculate agent workloads
  const agentWorkloads: AgentWorkload[] = agents.map((agent: User) => {
    const agentTickets = tickets.filter((t: Ticket) => t.assigned_agent?.id === agent.id);
    const activeTickets = agentTickets.filter((t: Ticket) => ['NEW', 'OPEN', 'IN_PROGRESS'].includes(t.status));
    const resolvedToday = agentTickets.filter((t: Ticket) => {
      if (t.status !== 'RESOLVED') return false;
      const today = new Date().toDateString();
      return new Date(t.updated_at).toDateString() === today;
    });

    // Calculate average resolution time (in hours)
    const resolvedTickets = agentTickets.filter((t: Ticket) => t.status === 'RESOLVED' && t.resolution_time);
    const avgResolutionTime = resolvedTickets.length > 0
      ? resolvedTickets.reduce((sum: number, t: Ticket) => sum + (t.resolution_time || 0), 0) / resolvedTickets.length
      : 0;

    return {
      agent,
      activeTickets: activeTickets.length,
      resolvedToday: resolvedToday.length,
      avgResolutionTime: Math.round(avgResolutionTime / 60) // Convert to hours
    };
  });

  // Get high priority tickets
  const highPriorityTickets = tickets
    .filter((t: Ticket) => ['HIGH', 'CRITICAL'].includes(t.priority) && t.status !== 'RESOLVED' && t.status !== 'CLOSED')
    .slice(0, 10);

  // Get tickets near SLA breach
  const slaWarningTickets = tickets
    .filter((t: Ticket) => {
      if (!t.sla_breach_time || t.status === 'RESOLVED' || t.status === 'CLOSED') return false;
      const breachTime = new Date(t.sla_breach_time);
      const now = new Date();
      const hoursUntilBreach = (breachTime.getTime() - now.getTime()) / (1000 * 60 * 60);
      return hoursUntilBreach >= 0 && hoursUntilBreach <= 2;
    })
    .slice(0, 10);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading team overview...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          Team Management Dashboard
        </h1>
        <p className="text-gray-500 mt-1">Monitor and manage your support team performance</p>
      </div>

      {/* Team Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
        <Card>
          <div className="p-4">
            <div className="text-sm text-gray-500">Total Tickets</div>
            <div className="text-3xl font-bold text-indigo-600 mt-2">{teamStats.totalTickets}</div>
          </div>
        </Card>
        
        <Card>
          <div className="p-4">
            <div className="text-sm text-gray-500">Active</div>
            <div className="text-3xl font-bold text-blue-600 mt-2">{teamStats.activeTickets}</div>
          </div>
        </Card>
        
        <Card>
          <div className="p-4">
            <div className="text-sm text-gray-500">Resolved Today</div>
            <div className="text-3xl font-bold text-green-600 mt-2">{teamStats.resolvedToday}</div>
          </div>
        </Card>
        
        <Card>
          <div className="p-4">
            <div className="text-sm text-gray-500">SLA Breaches</div>
            <div className="text-3xl font-bold text-red-600 mt-2">{teamStats.slaBreaches}</div>
          </div>
        </Card>
        
        <Card>
          <div className="p-4">
            <div className="text-sm text-gray-500">Unassigned</div>
            <div className="text-3xl font-bold text-orange-600 mt-2">{teamStats.unassigned}</div>
          </div>
        </Card>
      </div>

      {/* Quick Actions */}
      <div className="flex gap-3">
        <Link to="/tickets">
          <Button variant="default">View All Tickets</Button>
        </Link>
        <Link to="/tickets?assigned_to=unassigned">
          <Button variant="outline">Unassigned Queue</Button>
        </Link>
        <Link to="/users?role=AGENT">
          <Button variant="outline">Manage Team</Button>
        </Link>
      </div>

      {/* Agent Workload */}
      <Card>
        <div className="p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Team Workload</h2>
          
          {agentWorkloads.length === 0 ? (
            <div className="text-center py-8">
              <p className="text-gray-500">No agents found</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-gray-200">
                    <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Agent</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Active Tickets</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Resolved Today</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Avg Resolution</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-gray-700">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {agentWorkloads.map(({ agent, activeTickets, resolvedToday, avgResolutionTime }) => (
                    <tr key={agent.id} className="border-b border-gray-100 hover:bg-gray-50">
                      <td className="py-3 px-4">
                        <div>
                          <div className="font-medium text-gray-900">{agent.full_name || agent.username}</div>
                          <div className="text-sm text-gray-500">{agent.email}</div>
                        </div>
                      </td>
                      <td className="py-3 px-4">
                        <span className={`font-semibold ${activeTickets > 10 ? 'text-red-600' : activeTickets > 5 ? 'text-orange-600' : 'text-green-600'}`}>
                          {activeTickets}
                        </span>
                      </td>
                      <td className="py-3 px-4">
                        <span className="text-gray-900">{resolvedToday}</span>
                      </td>
                      <td className="py-3 px-4">
                        <span className="text-gray-900">{avgResolutionTime > 0 ? `${avgResolutionTime}h` : 'N/A'}</span>
                      </td>
                      <td className="py-3 px-4">
                        {agent.is_active ? (
                          <span className="text-xs px-2 py-1 rounded-full bg-green-100 text-green-800">Active</span>
                        ) : (
                          <span className="text-xs px-2 py-1 rounded-full bg-gray-100 text-gray-800">Inactive</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* High Priority Tickets */}
        <Card>
          <div className="p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900">High Priority Tickets</h2>
              <span className="text-sm text-gray-500">{highPriorityTickets.length} tickets</span>
            </div>
            
            {highPriorityTickets.length === 0 ? (
              <div className="text-center py-8">
                <p className="text-gray-500">No high priority tickets</p>
              </div>
            ) : (
              <div className="space-y-3">
                {highPriorityTickets.map((ticket) => (
                  <Link
                    key={ticket.id}
                    to={`/tickets/${ticket.id}`}
                    className="block p-4 border border-gray-200 rounded-lg hover:border-indigo-300 hover:shadow-sm transition-all"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-mono text-gray-500">#{ticket.ticket_number}</span>
                        <StatusBadge status={ticket.status} />
                        <PriorityBadge priority={ticket.priority} />
                      </div>
                    </div>
                    <h3 className="font-medium text-gray-900 mb-1">{ticket.title}</h3>
                    <p className="text-sm text-gray-500 line-clamp-1 mb-2">{ticket.description}</p>
                    <div className="flex items-center justify-between text-xs text-gray-400">
                      <span>{ticket.assigned_agent ? 'Assigned' : 'Unassigned'}</span>
                      <span>{new Date(ticket.created_at).toLocaleDateString()}</span>
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </Card>

        {/* SLA Warning Tickets */}
        <Card>
          <div className="p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900">SLA Warnings</h2>
              <span className="text-sm text-gray-500">{slaWarningTickets.length} tickets</span>
            </div>
            
            {slaWarningTickets.length === 0 ? (
              <div className="text-center py-8">
                <p className="text-gray-500">No SLA warnings</p>
                <p className="text-sm text-gray-400 mt-2">All tickets are within SLA limits</p>
              </div>
            ) : (
              <div className="space-y-3">
                {slaWarningTickets.map((ticket) => {
                  const breachTime = new Date(ticket.sla_breach_time!);
                  const now = new Date();
                  const hoursUntilBreach = Math.round((breachTime.getTime() - now.getTime()) / (1000 * 60 * 60));
                  
                  return (
                    <Link
                      key={ticket.id}
                      to={`/tickets/${ticket.id}`}
                      className="block p-4 border border-orange-200 bg-orange-50 rounded-lg hover:border-orange-300 hover:shadow-sm transition-all"
                    >
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex items-center gap-2">
                          <span className="text-sm font-mono text-gray-500">#{ticket.ticket_number}</span>
                          <StatusBadge status={ticket.status} />
                          <PriorityBadge priority={ticket.priority} />
                        </div>
                        <span className="text-xs font-semibold text-orange-600">
                          ⏰ {hoursUntilBreach}h left
                        </span>
                      </div>
                      <h3 className="font-medium text-gray-900 mb-1">{ticket.title}</h3>
                      <p className="text-sm text-gray-500 line-clamp-1 mb-2">{ticket.description}</p>
                      <div className="flex items-center justify-between text-xs text-gray-400">
                        <span>{ticket.assigned_agent ? 'Assigned' : 'Unassigned'}</span>
                        <span>{new Date(ticket.created_at).toLocaleDateString()}</span>
                      </div>
                    </Link>
                  );
                })}
              </div>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
};
