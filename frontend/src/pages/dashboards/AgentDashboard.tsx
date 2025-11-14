import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuthStore } from '../../store/authStore';
import { api } from '../../services/api';
import { useWebSocket } from '../../services/websocket';
import { Ticket } from '../../types';
import { Card } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { StatusBadge, PriorityBadge } from '../../components/ui/Badge';
import { AlertTriangle, Clock } from 'lucide-react';

export const AgentDashboard: React.FC = () => {
  const { user } = useAuthStore();
  const [myTickets, setMyTickets] = useState<Ticket[]>([]);
  const [unassignedTickets, setUnassignedTickets] = useState<Ticket[]>([]);
  const [loading, setLoading] = useState(true);
  const ws = useWebSocket();

  useEffect(() => {
    const fetchTickets = async () => {
      try {
        setLoading(true);
        
        // Fetch tickets assigned to me
        const myResponse = await api.get('/tickets/', {
          params: { 
            assigned_agent: user?.id,
            ordering: '-priority,-created_at'
          }
        });
        setMyTickets(myResponse.data.results || myResponse.data);

        // Fetch unassigned tickets
        const unassignedResponse = await api.get('/tickets/', {
          params: { 
            assigned_agent__isnull: true,
            status__in: 'NEW,OPEN',
            ordering: '-priority,-created_at',
            limit: 10
          }
        });
        setUnassignedTickets(unassignedResponse.data.results || unassignedResponse.data);
      } catch (error: any) {
        console.error('Failed to fetch tickets:', error);
      } finally {
        setLoading(false);
      }
    };

    if (user?.id) {
      fetchTickets();
    }
  }, [user?.id]);

  // WebSocket real-time updates
  useEffect(() => {
    if (!user?.id) return;

    const unsubscribeCreated = ws.onTicketCreated(() => {
      // Refresh unassigned queue when new ticket created
      api.get('/tickets/', {
        params: { 
          assigned_agent__isnull: true,
          status__in: 'NEW,OPEN',
          ordering: '-priority,-created_at',
          limit: 10
        }
      }).then(response => {
        setUnassignedTickets(response.data.results || response.data);
      });
    });

    const unsubscribeAssigned = ws.onTicketAssigned(() => {
      // Refresh both queues when ticket assigned
      api.get('/tickets/', {
        params: { assigned_agent: user.id, ordering: '-priority,-created_at' }
      }).then(response => {
        setMyTickets(response.data.results || response.data);
      });
      
      api.get('/tickets/', {
        params: { 
          assigned_agent__isnull: true,
          status__in: 'NEW,OPEN',
          ordering: '-priority,-created_at',
          limit: 10
        }
      }).then(response => {
        setUnassignedTickets(response.data.results || response.data);
      });
    });

    const unsubscribeUpdated = ws.onTicketUpdated((data: any) => {
      // Update ticket in my queue
      setMyTickets(prev => prev.map(ticket => 
        ticket.id === data.ticket_id
          ? { ...ticket, updated_at: new Date().toISOString() }
          : ticket
      ));
    });

    return () => {
      unsubscribeCreated();
      unsubscribeAssigned();
      unsubscribeUpdated();
    };
  }, [user?.id, ws]);

  // Calculate stats
  const myStats = {
    total: myTickets.length,
    open: myTickets.filter(t => ['NEW', 'OPEN', 'IN_PROGRESS'].includes(t.status)).length,
    highPriority: myTickets.filter(t => ['HIGH', 'CRITICAL'].includes(t.priority) && t.status !== 'RESOLVED' && t.status !== 'CLOSED').length,
    nearSLA: myTickets.filter(t => {
      if (!t.sla_breach_time || t.status === 'RESOLVED' || t.status === 'CLOSED') return false;
      const breachTime = new Date(t.sla_breach_time);
      const now = new Date();
      const hoursUntilBreach = (breachTime.getTime() - now.getTime()) / (1000 * 60 * 60);
      return hoursUntilBreach > 0 && hoursUntilBreach <= 2;
    }).length,
    resolved: myTickets.filter(t => t.status === 'RESOLVED').length
  };

  const handleTakeTicket = async (ticketId: number) => {
    try {
      await api.post(`/tickets/${ticketId}/assign/`, {
        assigned_to: user?.id
      });
      
      // Refresh tickets
      const myResponse = await api.get('/tickets/', {
        params: { assigned_to: user?.id }
      });
      setMyTickets(myResponse.data.results || myResponse.data);
      
      const unassignedResponse = await api.get('/tickets/', {
        params: { 
          assigned_to__isnull: true,
          status__in: 'NEW,OPEN',
          limit: 10
        }
      });
      setUnassignedTickets(unassignedResponse.data.results || unassignedResponse.data);
    } catch (error) {
      console.error('Failed to assign ticket:', error);
    }
  };

  // Use getSLAWarning only
  const getSLAWarning = (ticket: Ticket) => {
    if (!ticket.sla_breach_time || ticket.status === 'RESOLVED' || ticket.status === 'CLOSED') return null;
    
    const breachTime = new Date(ticket.sla_breach_time);
    const now = new Date();
    const hoursUntilBreach = (breachTime.getTime() - now.getTime()) / (1000 * 60 * 60);
    
    if (hoursUntilBreach <= 0) {
      return (
        <span className="text-xs font-semibold text-red-600 flex items-center gap-1">
          <AlertTriangle className="w-3 h-3" />
          SLA BREACHED
        </span>
      );
    } else if (hoursUntilBreach <= 2) {
      return (
        <span className="text-xs font-semibold text-orange-600 flex items-center gap-1">
          <Clock className="w-3 h-3" />
          {Math.round(hoursUntilBreach)}h until breach
        </span>
      );
    } else if (hoursUntilBreach <= 24) {
      return <span className="text-xs text-yellow-600">{Math.round(hoursUntilBreach)}h remaining</span>;
    }
    return null;
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          Welcome back, {user?.full_name || user?.username}
        </h1>
        <p className="text-gray-500 mt-1">Manage your ticket queue and provide excellent support</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
        <Card>
          <div className="p-4">
            <div className="text-sm text-gray-500">My Tickets</div>
            <div className="text-3xl font-bold text-indigo-600 mt-2">{myStats.total}</div>
          </div>
        </Card>
        
        <Card>
          <div className="p-4">
            <div className="text-sm text-gray-500">Active</div>
            <div className="text-3xl font-bold text-blue-600 mt-2">{myStats.open}</div>
          </div>
        </Card>
        
        <Card>
          <div className="p-4">
            <div className="text-sm text-gray-500">High Priority</div>
            <div className="text-3xl font-bold text-orange-600 mt-2">{myStats.highPriority}</div>
          </div>
        </Card>
        
        <Card>
          <div className="p-4">
            <div className="text-sm text-gray-500">Near SLA</div>
            <div className="text-3xl font-bold text-red-600 mt-2">{myStats.nearSLA}</div>
          </div>
        </Card>
        
        <Card>
          <div className="p-4">
            <div className="text-sm text-gray-500">Resolved Today</div>
            <div className="text-3xl font-bold text-green-600 mt-2">{myStats.resolved}</div>
          </div>
        </Card>
      </div>

      {/* Quick Actions */}
      <div className="flex gap-3">
        <Link to="/tickets">
          <Button variant="default">View All Tickets</Button>
        </Link>
        <Link to="/knowledge-base">
          <Button variant="outline">Browse Knowledge Base</Button>
        </Link>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* My Queue */}
        <Card>
          <div className="p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900">My Queue</h2>
              <span className="text-sm text-gray-500">{myTickets.length} tickets</span>
            </div>
            
            {myTickets.length === 0 ? (
              <div className="text-center py-8">
                <p className="text-gray-500 mb-4">No tickets assigned to you</p>
                <p className="text-sm text-gray-400">Check unassigned tickets to pick up new work</p>
              </div>
            ) : (
              <div className="space-y-3">
                {myTickets.slice(0, 8).map((ticket) => (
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
                      {getSLAWarning(ticket)}
                    </div>
                    <h3 className="font-medium text-gray-900 mb-1">{ticket.title}</h3>
                    <p className="text-sm text-gray-500 line-clamp-2 mb-2">{ticket.description}</p>
                    <div className="flex items-center justify-between text-xs text-gray-400">
                      <span>{ticket.category}</span>
                      <span>{new Date(ticket.created_at).toLocaleDateString()}</span>
                    </div>
                  </Link>
                ))}
              </div>
            )}
            
            {myTickets.length > 8 && (
              <div className="mt-4 text-center">
                <Link to="/tickets?assigned_to=me">
                  <Button variant="ghost" size="sm">View All My Tickets →</Button>
                </Link>
              </div>
            )}
          </div>
        </Card>

        {/* Unassigned Tickets */}
        <Card>
          <div className="p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900">Unassigned Tickets</h2>
              <span className="text-sm text-gray-500">{unassignedTickets.length} available</span>
            </div>
            
            {unassignedTickets.length === 0 ? (
              <div className="text-center py-8">
                <p className="text-gray-500">No unassigned tickets</p>
                <p className="text-sm text-gray-400 mt-2">Great job! All tickets are being handled</p>
              </div>
            ) : (
              <div className="space-y-3">
                {unassignedTickets.map((ticket) => (
                  <div
                    key={ticket.id}
                    className="p-4 border border-gray-200 rounded-lg hover:border-indigo-200 transition-all"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-mono text-gray-500">#{ticket.ticket_number}</span>
                        <StatusBadge status={ticket.status} />
                        <PriorityBadge priority={ticket.priority} />
                      </div>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleTakeTicket(ticket.id)}
                      >
                        Take
                      </Button>
                    </div>
                    <h3 className="font-medium text-gray-900 mb-1">{ticket.title}</h3>
                    <p className="text-sm text-gray-500 line-clamp-2 mb-2">{ticket.description}</p>
                    <div className="flex items-center justify-between text-xs text-gray-400">
                      <span>{ticket.category}</span>
                      <span>{new Date(ticket.created_at).toLocaleDateString()}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
            
            {unassignedTickets.length >= 10 && (
              <div className="mt-4 text-center">
                <Link to="/tickets?assigned_to=unassigned">
                  <Button variant="ghost" size="sm">View All Unassigned →</Button>
                </Link>
              </div>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
};
