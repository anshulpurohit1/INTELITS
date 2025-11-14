import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { ticketsAPI } from '../services/api'
import { useAuthStore } from '../store/authStore'
import { useWebSocket } from '../services/websocket'
import {
  ArrowLeft, Clock, User, Tag, MapPin, Calendar, AlertTriangle,
  MessageSquare, History, Paperclip, Send, Edit, CheckCircle,
  Download, Sparkles
} from 'lucide-react'
import type { TicketComment, TicketHistory } from '../types'

export default function TicketDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user } = useAuthStore()
  const queryClient = useQueryClient()
  const ws = useWebSocket()
  
  const [activeTab, setActiveTab] = useState<'comments' | 'history'>('comments')
  const [newComment, setNewComment] = useState('')
  const [isEditing, setIsEditing] = useState(false)
  const [editedStatus, setEditedStatus] = useState('')
  const [editedPriority, setEditedPriority] = useState('')
  const [showAISuggestion, setShowAISuggestion] = useState(false)

  const isStaff = ['ADMIN', 'MANAGER', 'AGENT'].includes(user?.role || '')

  // WebSocket real-time updates
  useEffect(() => {
    const unsubscribeUpdated = ws.onTicketUpdated((data: any) => {
      if (data.ticket_id === Number(id)) {
        queryClient.invalidateQueries({ queryKey: ['ticket', id] })
      }
    })

    const unsubscribeCommented = ws.onTicketCommented((data: any) => {
      if (data.ticket_id === Number(id)) {
        queryClient.invalidateQueries({ queryKey: ['ticket-comments', id] })
        queryClient.invalidateQueries({ queryKey: ['ticket-history', id] })
      }
    })

    const unsubscribeSLA = ws.onSLAWarning((data: any) => {
      if (data.ticket_id === Number(id)) {
        queryClient.invalidateQueries({ queryKey: ['ticket', id] })
      }
    })

    return () => {
      unsubscribeUpdated()
      unsubscribeCommented()
      unsubscribeSLA()
    }
  }, [id, ws, queryClient])

  // Fetch ticket details
  const { data: ticket, isLoading } = useQuery({
    queryKey: ['ticket', id],
    queryFn: async () => {
      const response = await ticketsAPI.get(Number(id))
      setEditedStatus(response.data.status)
      setEditedPriority(response.data.priority)
      return response.data
    },
    enabled: !!id,
  })

  // Fetch comments
  const { data: comments = [] } = useQuery({
    queryKey: ['ticket-comments', id],
    queryFn: async () => {
      const response = await ticketsAPI.getComments(Number(id))
      return response.data
    },
    enabled: !!id,
  })

  // Fetch history
  const { data: history = [] } = useQuery({
    queryKey: ['ticket-history', id],
    queryFn: async () => {
      const response = await ticketsAPI.getHistory(Number(id))
      return response.data
    },
    enabled: !!id,
  })

  // Add comment mutation
  const addCommentMutation = useMutation({
    mutationFn: (comment: string) =>
      ticketsAPI.addComment(Number(id), { comment_text: comment, is_internal: false }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ticket-comments', id] })
      queryClient.invalidateQueries({ queryKey: ['ticket-history', id] })
      setNewComment('')
    },
  })

  // Update ticket mutation
  const updateMutation = useMutation({
    mutationFn: (data: any) => ticketsAPI.update(Number(id), data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ticket', id] })
      queryClient.invalidateQueries({ queryKey: ['ticket-history', id] })
      setIsEditing(false)
    },
  })

  // Resolve ticket mutation
  const resolveMutation = useMutation({
    mutationFn: (resolution: string) =>
      ticketsAPI.resolve(Number(id), resolution),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ticket', id] })
      queryClient.invalidateQueries({ queryKey: ['ticket-history', id] })
    },
  })

  // AI suggestion mutation
  const aiSuggestionMutation = useMutation({
    mutationFn: () => ticketsAPI.aiSuggest(Number(id)),
    onSuccess: () => {
      setShowAISuggestion(true)
    },
  })

  const handleAddComment = () => {
    if (newComment.trim()) {
      addCommentMutation.mutate(newComment)
    }
  }

  const handleUpdate = () => {
    updateMutation.mutate({
      status: editedStatus,
      priority: editedPriority,
    })
  }

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      OPEN: 'bg-blue-100 text-blue-800 border-blue-200',
      IN_PROGRESS: 'bg-yellow-100 text-yellow-800 border-yellow-200',
      WAITING_CUSTOMER: 'bg-purple-100 text-purple-800 border-purple-200',
      WAITING_AGENT: 'bg-orange-100 text-orange-800 border-orange-200',
      RESOLVED: 'bg-green-100 text-green-800 border-green-200',
      CLOSED: 'bg-gray-100 text-gray-800 border-gray-200',
    }
    return colors[status] || 'bg-gray-100 text-gray-800'
  }

  const getPriorityColor = (priority: string) => {
    const colors: Record<string, string> = {
      LOW: 'text-green-600 bg-green-50',
      MEDIUM: 'text-yellow-600 bg-yellow-50',
      HIGH: 'text-orange-600 bg-orange-50',
      CRITICAL: 'text-red-600 bg-red-50',
    }
    return colors[priority] || 'text-gray-600 bg-gray-50'
  }

  if (isLoading || !ticket) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
          <p className="text-gray-600 mt-4">Loading ticket...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="h-full bg-gray-50 overflow-auto">
      <div className="max-w-7xl mx-auto p-6">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <button
              onClick={() => navigate(-1)}
              className="flex items-center gap-2 text-gray-600 hover:text-gray-900"
            >
              <ArrowLeft className="w-5 h-5" />
              Back to tickets
            </button>
            
            {isStaff && (
              <div className="flex items-center gap-3">
                {!isEditing ? (
                  <button
                    onClick={() => setIsEditing(true)}
                    className="flex items-center gap-2 px-4 py-2 text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50"
                  >
                    <Edit className="w-4 h-4" />
                    Edit
                  </button>
                ) : (
                  <>
                    <button
                      onClick={() => setIsEditing(false)}
                      className="px-4 py-2 text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50"
                    >
                      Cancel
                    </button>
                    <button
                      onClick={handleUpdate}
                      disabled={updateMutation.isPending}
                      className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50"
                    >
                      Save Changes
                    </button>
                  </>
                )}
              </div>
            )}
          </div>

          <div className="flex items-start justify-between">
            <div className="flex-1">
              <div className="flex items-center gap-3 mb-2">
                <h1 className="text-2xl font-bold text-gray-900">{ticket.title}</h1>
                <span className="text-gray-500">#{ticket.ticket_number}</span>
              </div>
              
              <div className="flex items-center gap-4 flex-wrap">
                {isEditing ? (
                  <>
                    <select
                      value={editedStatus}
                      onChange={(e) => setEditedStatus(e.target.value)}
                      className="px-3 py-1 border border-gray-300 rounded-lg text-sm"
                    >
                      <option value="OPEN">Open</option>
                      <option value="IN_PROGRESS">In Progress</option>
                      <option value="WAITING_CUSTOMER">Waiting Customer</option>
                      <option value="WAITING_AGENT">Waiting Agent</option>
                      <option value="RESOLVED">Resolved</option>
                      <option value="CLOSED">Closed</option>
                    </select>
                    <select
                      value={editedPriority}
                      onChange={(e) => setEditedPriority(e.target.value)}
                      className="px-3 py-1 border border-gray-300 rounded-lg text-sm"
                    >
                      <option value="LOW">Low</option>
                      <option value="MEDIUM">Medium</option>
                      <option value="HIGH">High</option>
                      <option value="CRITICAL">Critical</option>
                    </select>
                  </>
                ) : (
                  <>
                    <span className={`px-3 py-1 rounded-full text-xs font-medium border ${getStatusColor(ticket.status)}`}>
                      {ticket.status.replace(/_/g, ' ')}
                    </span>
                    <span className={`px-3 py-1 rounded-lg text-xs font-medium ${getPriorityColor(ticket.priority)}`}>
                      {ticket.priority}
                    </span>
                  </>
                )}
                
                <div className="flex items-center gap-2 text-sm text-gray-600">
                  <Tag className="w-4 h-4" />
                  {ticket.category}
                </div>
                <div className="flex items-center gap-2 text-sm text-gray-600">
                  <MapPin className="w-4 h-4" />
                  {ticket.location}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 3-Column Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Left Column - Metadata & Actions */}
          <div className="lg:col-span-3">
            <div className="space-y-6">
              {/* Ticket Info */}
              <div className="bg-white rounded-lg shadow-sm p-6">
                <h3 className="font-semibold text-gray-900 mb-4">Ticket Information</h3>
                <div className="space-y-3">
                  <div>
                    <div className="text-xs text-gray-500 mb-1">Created</div>
                    <div className="flex items-center gap-2 text-sm">
                      <Calendar className="w-4 h-4 text-gray-400" />
                      {new Date(ticket.created_at).toLocaleString()}
                    </div>
                  </div>
                  
                  <div>
                    <div className="text-xs text-gray-500 mb-1">Created By</div>
                    <div className="flex items-center gap-2 text-sm">
                      <User className="w-4 h-4 text-gray-400" />
                      {ticket.requester.full_name}
                    </div>
                  </div>
                  
                  {ticket.assigned_agent && (
                    <div>
                      <div className="text-xs text-gray-500 mb-1">Assigned To</div>
                      <div className="flex items-center gap-2 text-sm">
                        <User className="w-4 h-4 text-gray-400" />
                        {ticket.assigned_agent.full_name}
                      </div>
                    </div>
                  )}
                  
                  <div>
                    <div className="text-xs text-gray-500 mb-1">Last Updated</div>
                    <div className="flex items-center gap-2 text-sm">
                      <Clock className="w-4 h-4 text-gray-400" />
                      {new Date(ticket.updated_at).toLocaleString()}
                    </div>
                  </div>
                </div>
              </div>

              {/* SLA Info - Only if breach detected */}
              {ticket.is_sla_breached && (
                <div className="bg-white rounded-lg shadow-sm p-6">
                  <h3 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
                    <AlertTriangle className="w-5 h-5 text-red-600" />
                    SLA Breach Detected
                  </h3>
                  <div className="space-y-3">
                    <div>
                      <div className="text-xs text-gray-500 mb-1">Breach Time</div>
                      <div className="flex items-center gap-2 text-sm text-red-600">
                        <Clock className="w-4 h-4" />
                        {ticket.sla_breach_time
                          ? new Date(ticket.sla_breach_time).toLocaleString()
                          : 'N/A'}
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* Quick Actions */}
              {isStaff && (
                <div className="bg-white rounded-lg shadow-sm p-6">
                  <h3 className="font-semibold text-gray-900 mb-4">Quick Actions</h3>
                  <div className="space-y-2">
                    <button
                      onClick={() => aiSuggestionMutation.mutate()}
                      disabled={aiSuggestionMutation.isPending}
                      className="w-full flex items-center gap-2 px-4 py-2 text-purple-700 bg-purple-50 rounded-lg hover:bg-purple-100 transition-colors"
                    >
                      <Sparkles className="w-4 h-4" />
                      Get AI Suggestion
                    </button>
                    
                    {ticket.status !== 'RESOLVED' && ticket.status !== 'CLOSED' && (
                      <button
                        onClick={() => resolveMutation.mutate('Resolved by agent')}
                        disabled={resolveMutation.isPending}
                        className="w-full flex items-center gap-2 px-4 py-2 text-green-700 bg-green-50 rounded-lg hover:bg-green-100 transition-colors"
                      >
                        <CheckCircle className="w-4 h-4" />
                        Mark Resolved
                      </button>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Center Column - Description & Timeline */}
          <div className="lg:col-span-6">
            <div className="space-y-6">
              {/* Description */}
              <div className="bg-white rounded-lg shadow-sm p-6">
                <h3 className="font-semibold text-gray-900 mb-4">Description</h3>
                <div className="prose max-w-none text-gray-700">
                  {ticket.description}
                </div>
                
                {ticket.attachments && ticket.attachments.length > 0 && (
                  <div className="mt-6 pt-6 border-t border-gray-200">
                    <h4 className="font-medium text-gray-900 mb-3">Attachments</h4>
                    <div className="space-y-2">
                      {ticket.attachments.map((attachment: any) => (
                        <div key={attachment.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                          <div className="flex items-center gap-3">
                            <Paperclip className="w-4 h-4 text-gray-400" />
                            <span className="text-sm text-gray-900">{attachment.file_name}</span>
                          </div>
                          <button className="text-indigo-600 hover:text-indigo-800">
                            <Download className="w-4 h-4" />
                          </button>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* AI Suggestion */}
              {showAISuggestion && aiSuggestionMutation.data && (
                <div className="bg-gradient-to-r from-purple-50 to-indigo-50 rounded-lg shadow-sm p-6 border border-purple-200">
                  <div className="flex items-start gap-3">
                    <Sparkles className="w-6 h-6 text-purple-600 flex-shrink-0 mt-1" />
                    <div className="flex-1">
                      <h3 className="font-semibold text-purple-900 mb-2">AI Resolution Suggestion</h3>
                      
                      {aiSuggestionMutation.data.data.resolution_steps && (
                        <div className="space-y-2 mb-4">
                          {aiSuggestionMutation.data.data.resolution_steps.map((step, idx) => (
                            <div key={idx} className="text-sm">
                              <span className="font-medium text-purple-900">{step.step}.</span>
                              <span className="text-purple-800 ml-2">{step.action}</span>
                            </div>
                          ))}
                        </div>
                      )}
                      
                      <div className="mt-4 flex items-center gap-3 text-xs text-purple-700">
                        <span>Confidence: {(aiSuggestionMutation.data.data.confidence * 100).toFixed(0)}%</span>
                        {aiSuggestionMutation.data.data.estimated_time_minutes && (
                          <span>• Est. Time: {aiSuggestionMutation.data.data.estimated_time_minutes} min</span>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Right Column - Comments & History */}
            <div className="lg:col-span-3 bg-white rounded-lg shadow-sm overflow-hidden">
              {/* Tabs */}
              <div className="flex border-b border-gray-200">
                <button
                  onClick={() => setActiveTab('comments')}
                  className={`flex-1 px-4 py-3 text-sm font-medium ${
                    activeTab === 'comments'
                      ? 'text-indigo-600 border-b-2 border-indigo-600'
                      : 'text-gray-600 hover:text-gray-900'
                  }`}
                >
                  <div className="flex items-center justify-center gap-2">
                    <MessageSquare className="w-4 h-4" />
                    Comments ({comments.length})
                  </div>
                </button>
                <button
                  onClick={() => setActiveTab('history')}
                  className={`flex-1 px-4 py-3 text-sm font-medium ${
                    activeTab === 'history'
                      ? 'text-indigo-600 border-b-2 border-indigo-600'
                      : 'text-gray-600 hover:text-gray-900'
                  }`}
                >
                  <div className="flex items-center justify-center gap-2">
                    <History className="w-4 h-4" />
                    History ({history.length})
                  </div>
                </button>
              </div>

              {/* Content */}
              <div className="p-4 max-h-[600px] overflow-y-auto">
                {activeTab === 'comments' ? (
                  <div className="space-y-4">
                    {comments.length === 0 ? (
                      <p className="text-center text-gray-500 text-sm py-8">No comments yet</p>
                    ) : (
                      comments.map((comment: TicketComment) => (
                        <div key={comment.id} className="bg-gray-50 rounded-lg p-4">
                          <div className="flex items-start gap-3">
                            <div className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center flex-shrink-0">
                              <User className="w-4 h-4 text-indigo-600" />
                            </div>
                            <div className="flex-1 min-w-0">
                              <div className="flex items-center justify-between mb-1">
                                <span className="text-sm font-medium text-gray-900">
                                  {comment.author.full_name}
                                </span>
                                <span className="text-xs text-gray-500">
                                  {new Date(comment.created_at).toLocaleString()}
                                </span>
                              </div>
                              <p className="text-sm text-gray-700">{comment.comment_text}</p>
                            </div>
                          </div>
                        </div>
                      ))
                    )}

                    {/* Add Comment */}
                    <div className="pt-4 border-t border-gray-200">
                      <textarea
                        value={newComment}
                        onChange={(e) => setNewComment(e.target.value)}
                        placeholder="Add a comment..."
                        rows={3}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent text-sm"
                      />
                      <button
                        onClick={handleAddComment}
                        disabled={!newComment.trim() || addCommentMutation.isPending}
                        className="mt-2 w-full flex items-center justify-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        <Send className="w-4 h-4" />
                        {addCommentMutation.isPending ? 'Sending...' : 'Send Comment'}
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {history.length === 0 ? (
                      <p className="text-center text-gray-500 text-sm py-8">No history yet</p>
                    ) : (
                      history.map((item: TicketHistory) => (
                        <div key={item.id} className="border-l-2 border-gray-200 pl-4 pb-3">
                          <div className="flex items-center gap-2 mb-1">
                            <span className="text-xs font-medium text-gray-900">
                              {item.changed_by.full_name}
                            </span>
                            <span className="text-xs text-gray-500">
                              {new Date(item.created_at).toLocaleString()}
                            </span>
                          </div>
                          <p className="text-sm text-gray-700">{item.action}</p>
                          {item.field_name && (
                            <p className="text-xs text-gray-500 mt-1">
                              {item.field_name}: {item.old_value} → {item.new_value}
                            </p>
                          )}
                        </div>
                      ))
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
