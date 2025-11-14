// User types
export type UserRole = 'ADMIN' | 'MANAGER' | 'AGENT' | 'END_USER'
export type Location = 'CTP' | 'MOHALI'

export interface User {
  id: number
  username: string
  email: string
  role: UserRole
  full_name: string
  phone_number?: string
  department?: string
  location: Location
  is_active: boolean
  date_joined: string
  last_login?: string
}

// Ticket types
export type TicketStatus = 'OPEN' | 'IN_PROGRESS' | 'PENDING' | 'RESOLVED' | 'CLOSED' | 'CANCELLED'
export type TicketPriority = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'
export type TicketCategory = 'HARDWARE' | 'SOFTWARE' | 'NETWORK' | 'ACCESS' | 'EMAIL' | 'OTHER'

export interface Ticket {
  id: number
  ticket_number: string
  title: string
  description: string
  category: TicketCategory
  priority: TicketPriority
  status: TicketStatus
  location: Location
  department?: string
  requester: User
  assigned_agent?: User
  ai_classified: boolean
  ai_confidence_score?: number
  ai_suggested_category?: TicketCategory
  ai_suggested_priority?: TicketPriority
  created_at: string
  updated_at: string
  resolved_at?: string
  closed_at?: string
  sla_breach_time?: string
  is_sla_breached: boolean
  resolution_time?: number
  comment_count?: number
  has_unread_comments?: boolean
}

export interface TicketDetail extends Ticket {
  comments: TicketComment[]
  history: TicketHistory[]
  attachments: TicketAttachment[]
}

export interface TicketComment {
  id: number
  ticket: number
  author: User
  comment_text: string
  is_internal: boolean
  is_ai_generated: boolean
  created_at: string
}

export interface TicketHistory {
  id: number
  ticket: number
  changed_by: User
  action: string
  field_name?: string
  old_value?: string
  new_value?: string
  created_at: string
}

export interface TicketAttachment {
  id: number
  ticket: number
  file: string
  file_name: string
  file_size: number
  uploaded_by: User
  uploaded_at: string
}

// AI Response types
export type AIResponseType = 'AUTO_RESPONSE' | 'CLASSIFICATION' | 'RESOLUTION_SUGGESTION' | 'ESCALATION_PREDICTION' | 'KB_SEARCH'

export interface AIResponse {
  id: number
  ticket: number
  response_type: AIResponseType
  prompt_sent: string
  response_received: string
  confidence_score: number
  model_used: string
  was_sent_to_user: boolean
  created_at: string
}

export interface AIClassification {
  category: TicketCategory
  priority: TicketPriority
  confidence: number
  keywords: string[]
  is_security_related: boolean
  reasoning: string
}

export interface AIAutoResponse {
  response: string
  confidence: number
  should_send: boolean
  resolution_steps: string[]
  requires_agent_review: boolean
  estimated_resolution_time: string
  additional_notes: string
}

export interface AIResolutionSuggestion {
  resolution_steps: Array<{
    step: number
    action: string
    expected_outcome: string
  }>
  alternative_approaches: string[]
  estimated_time_minutes: number
  precautions: string[]
  confidence: number
  requires_escalation: boolean
  escalation_reason?: string
}

export interface AIEscalationPrediction {
  should_escalate: boolean
  escalation_urgency: 'LOW' | 'MEDIUM' | 'HIGH'
  reasons: string[]
  recommended_action: string
  escalate_to: 'SENIOR_AGENT' | 'MANAGER' | 'TECHNICAL_LEAD'
  confidence: number
}

// Knowledge Base types
export type KBCategory = 'HARDWARE' | 'SOFTWARE' | 'NETWORK' | 'ACCESS' | 'EMAIL' | 'PROCEDURES' | 'POLICIES' | 'FAQ'

export interface KnowledgeBase {
  id: number
  title: string
  content: string
  category: KBCategory
  tags: string[]
  author: User
  is_published: boolean
  view_count: number
  helpful_count: number
  not_helpful_count: number
  created_at: string
  updated_at: string
}

export interface KBSearchResult {
  article: KnowledgeBase
  relevance_score: number
  relevance_reason: string
}

// SLA types
export interface SLAPolicy {
  id: number
  name: string
  description: string
  priority: TicketPriority
  location: Location
  response_time_hours: number
  resolution_time_hours: number
  business_hours_only: boolean
  is_active: boolean
}

export interface SLABreach {
  id: number
  ticket: number
  policy: SLAPolicy
  breach_time: string
  breach_type: 'RESPONSE' | 'RESOLUTION'
  breach_duration_hours: number
}

// Agent Shift types
export interface AgentShift {
  id: number
  agent: User
  shift_date: string
  start_time: string
  end_time: string
  location: Location
  is_available: boolean
}

export interface AgentAvailability {
  id: number
  agent: User
  location: Location
  current_workload: number
  max_concurrent_tickets: number
  is_available: boolean
  average_resolution_time: number
}

// Analytics types
export interface TicketStats {
  total_tickets: number
  open_tickets: number
  in_progress_tickets: number
  resolved_tickets: number
  closed_tickets: number
  avg_resolution_time: number
  sla_compliance_rate: number
  by_category: Record<TicketCategory, number>
  by_priority: Record<TicketPriority, number>
  by_location: Record<Location, number>
}

export interface AgentPerformance {
  agent: User
  total_tickets: number
  resolved_tickets: number
  avg_resolution_time: number
  customer_satisfaction: number
  sla_compliance_rate: number
}

// API Request/Response types
export interface LoginRequest {
  username: string
  password: string
}

export interface LoginResponse {
  access: string
  refresh: string
  user: User
}

export interface TokenRefreshRequest {
  refresh: string
}

export interface TokenRefreshResponse {
  access: string
}

export interface CreateTicketRequest {
  title: string
  description: string
  category?: TicketCategory
  priority?: TicketPriority
  location?: Location
  department?: string
}

export interface UpdateTicketRequest {
  title?: string
  description?: string
  category?: TicketCategory
  priority?: TicketPriority
  status?: TicketStatus
}

export interface AssignTicketRequest {
  assigned_agent_id: number
}

export interface BulkAssignRequest {
  ticket_ids: number[]
  agent_id: number
}

export interface AddCommentRequest {
  comment_text: string
  is_internal?: boolean
}

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

// Filter and Query types
export interface TicketFilters {
  status?: TicketStatus | TicketStatus[]
  priority?: TicketPriority | TicketPriority[]
  category?: TicketCategory | TicketCategory[]
  location?: Location
  assigned_agent?: number
  requester?: number
  search?: string
  created_after?: string
  created_before?: string
  sla_breached?: boolean
  ordering?: string
}

export interface UserFilters {
  role?: UserRole
  location?: Location
  is_active?: boolean
  search?: string
}

// Notification types
export type NotificationType = 'TICKET_CREATED' | 'TICKET_UPDATED' | 'TICKET_ASSIGNED' | 'TICKET_COMMENTED' | 'SLA_WARNING' | 'SLA_BREACHED'

export interface Notification {
  id: string
  type: NotificationType
  title: string
  message: string
  ticket?: Ticket
  read: boolean
  created_at: string
}

// WebSocket message types
export interface WSMessage {
  type: NotificationType
  data: any
  timestamp: string
}

export interface TicketWSMessage extends WSMessage {
  type: 'TICKET_CREATED' | 'TICKET_UPDATED' | 'TICKET_ASSIGNED' | 'TICKET_COMMENTED'
  data: {
    ticket_id: number
    ticket_number: string
    action: string
    user?: User
  }
}

export interface SLAWSMessage extends WSMessage {
  type: 'SLA_WARNING' | 'SLA_BREACHED'
  data: {
    ticket_id: number
    ticket_number: string
    breach_type: 'RESPONSE' | 'RESOLUTION'
    time_remaining?: number
  }
}
