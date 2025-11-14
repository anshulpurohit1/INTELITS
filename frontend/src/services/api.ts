import axios, { AxiosError, AxiosResponse } from 'axios'
import { useAuthStore } from '../store/authStore'
import type {
  LoginRequest,
  LoginResponse,
  TokenRefreshResponse,
  User,
  Ticket,
  TicketDetail,
  CreateTicketRequest,
  UpdateTicketRequest,
  AssignTicketRequest,
  BulkAssignRequest,
  AddCommentRequest,
  TicketComment,
  TicketHistory,
  PaginatedResponse,
  TicketFilters,
  UserFilters,
  AIResolutionSuggestion,
  KnowledgeBase,
  KBSearchResult,
  TicketStats,
  AgentPerformance,
} from '../types'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = useAuthStore.getState().accessToken
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error: AxiosError) => Promise.reject(error)
)

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response: AxiosResponse) => response,
  async (error: AxiosError) => {
    const originalRequest: any = error.config

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      try {
        const refreshToken = useAuthStore.getState().refreshToken
        const response = await axios.post<TokenRefreshResponse>(`${API_BASE_URL}/auth/token/refresh/`, {
          refresh: refreshToken,
        })

        const { access } = response.data
        useAuthStore.getState().login(
          access,
          refreshToken!,
          useAuthStore.getState().user!
        )

        originalRequest.headers.Authorization = `Bearer ${access}`
        return api(originalRequest)
      } catch (refreshError) {
        useAuthStore.getState().logout()
        window.location.href = '/login'
        return Promise.reject(refreshError)
      }
    }

    return Promise.reject(error)
  }
)

// ======================
// Authentication API
// ======================
export const authAPI = {
  login: (data: LoginRequest) =>
    api.post<LoginResponse>('/auth/login/', data),
  
  logout: () =>
    api.post('/auth/logout/'),
  
  refreshToken: (refresh: string) =>
    api.post<TokenRefreshResponse>('/auth/token/refresh/', { refresh }),
  
  getProfile: () =>
    api.get<User>('/users/me/'),
  
  updateProfile: (data: Partial<User>) =>
    api.patch<User>('/users/me/', data),
  
  changePassword: (oldPassword: string, newPassword: string) =>
    api.post('/users/change_password/', {
      old_password: oldPassword,
      new_password: newPassword,
    }),
}

// ======================
// Tickets API
// ======================
export const ticketsAPI = {
  // List and retrieve
  list: (params?: TicketFilters) =>
    api.get<PaginatedResponse<Ticket>>('/tickets/', { params }),
  
  get: (id: number) =>
    api.get<TicketDetail>(`/tickets/${id}/`),
  
  create: (data: CreateTicketRequest) =>
    api.post<TicketDetail>('/tickets/', data),
  
  update: (id: number, data: UpdateTicketRequest) =>
    api.patch<TicketDetail>(`/tickets/${id}/`, data),
  
  delete: (id: number) =>
    api.delete(`/tickets/${id}/`),
  
  // Actions
  assign: (id: number, data: AssignTicketRequest) =>
    api.post<TicketDetail>(`/tickets/${id}/assign/`, data),
  
  bulkAssign: (data: BulkAssignRequest) =>
    api.post('/tickets/bulk_assign/', data),
  
  addComment: (id: number, data: AddCommentRequest) =>
    api.post<TicketComment>(`/tickets/${id}/add_comment/`, data),
  
  getComments: (id: number) =>
    api.get<TicketComment[]>(`/tickets/${id}/comments/`),
  
  getHistory: (id: number) =>
    api.get<TicketHistory[]>(`/tickets/${id}/history/`),
  
  escalate: (id: number, reason: string) =>
    api.post<TicketDetail>(`/tickets/${id}/escalate/`, { reason }),
  
  resolve: (id: number, resolution: string) =>
    api.post<TicketDetail>(`/tickets/${id}/resolve/`, { resolution }),
  
  // AI-powered features
  aiSuggest: (id: number) =>
    api.post<AIResolutionSuggestion>(`/tickets/${id}/ai_suggest/`),
  
  classifyTicket: (title: string, description: string) =>
    api.post('/ai/classify/', { title, description }),
  
  // Filtered views
  myTickets: () =>
    api.get<PaginatedResponse<Ticket>>('/tickets/my_tickets/'),
  
  agentQueue: () =>
    api.get<PaginatedResponse<Ticket>>('/tickets/queue/'),
}

// ======================
// Users API
// ======================
export const usersAPI = {
  list: (params?: UserFilters) =>
    api.get<PaginatedResponse<User>>('/users/', { params }),
  
  get: (id: number) =>
    api.get<User>(`/users/${id}/`),
  
  create: (data: Partial<User> & { password: string }) =>
    api.post<User>('/users/', data),
  
  update: (id: number, data: Partial<User>) =>
    api.patch<User>(`/users/${id}/`, data),
  
  delete: (id: number) =>
    api.delete(`/users/${id}/`),
  
  // Get available agents for assignment
  getAgents: (location?: string) =>
    api.get<User[]>('/users/agents/', { params: { location } }),
}

// ======================
// Knowledge Base API
// ======================
export const knowledgeBaseAPI = {
  list: (params?: { category?: string; search?: string }) =>
    api.get<PaginatedResponse<KnowledgeBase>>('/kb/', { params }),
  
  get: (id: number) =>
    api.get<KnowledgeBase>(`/kb/${id}/`),
  
  search: (query: string, category?: string) =>
    api.get<KBSearchResult[]>('/kb/search/', {
      params: { query, category },
    }),
  
  markHelpful: (id: number, helpful: boolean) =>
    api.post(`/kb/${id}/feedback/`, { helpful }),
  
  incrementViews: (id: number) =>
    api.post(`/kb/${id}/view/`),
}

// ======================
// Analytics API
// ======================
export const analyticsAPI = {
  getTicketStats: (params?: {
    start_date?: string
    end_date?: string
    location?: string
  }) =>
    api.get<TicketStats>('/analytics/ticket-stats/', { params }),
  
  getAgentPerformance: (params?: {
    start_date?: string
    end_date?: string
    location?: string
  }) =>
    api.get<AgentPerformance[]>('/analytics/agent-performance/', { params }),
  
  getSLACompliance: (params?: {
    start_date?: string
    end_date?: string
  }) =>
    api.get('/analytics/sla-compliance/', { params }),
}

// ======================
// File Upload API
// ======================
export const uploadAPI = {
  uploadAttachment: (ticketId: number, file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('ticket', ticketId.toString())
    
    return api.post(`/tickets/${ticketId}/attachments/`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },
}

export default api
