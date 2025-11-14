import { useEffect } from 'react'
import { useAuthStore } from '../store/authStore'
import type { WSMessage, TicketWSMessage, SLAWSMessage } from '../types'

class WebSocketService {
  private socket: WebSocket | null = null
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 3000
  private listeners: Map<string, Set<(data: any) => void>> = new Map()
  private isConnecting = false

  connect() {
    if (this.socket?.readyState === WebSocket.OPEN || this.isConnecting) {
      console.log('WebSocket already connected or connecting')
      return
    }

    const token = useAuthStore.getState().accessToken
    if (!token) {
      console.warn('No auth token available for WebSocket connection')
      return
    }

    this.isConnecting = true
    const WS_BASE_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws'
    const wsUrl = `${WS_BASE_URL}/tickets/?token=${token}`

    try {
      this.socket = new WebSocket(wsUrl)

      this.socket.onopen = () => {
        console.log('WebSocket connected')
        this.isConnecting = false
        this.reconnectAttempts = 0
      }

      this.socket.onmessage = (event) => {
        try {
          const message: WSMessage = JSON.parse(event.data)
          this.handleMessage(message)
        } catch (error) {
          console.error('Error parsing WebSocket message:', error)
        }
      }

      this.socket.onerror = (error) => {
        console.error('WebSocket error:', error)
        this.isConnecting = false
      }

      this.socket.onclose = () => {
        console.log('WebSocket disconnected')
        this.isConnecting = false
        this.socket = null
        this.attemptReconnect()
      }
    } catch (error) {
      console.error('Error creating WebSocket connection:', error)
      this.isConnecting = false
    }
  }

  disconnect() {
    if (this.socket) {
      this.socket.close()
      this.socket = null
    }
    this.reconnectAttempts = this.maxReconnectAttempts // Prevent reconnection
  }

  private attemptReconnect() {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.log('Max reconnect attempts reached')
      return
    }

    this.reconnectAttempts++
    console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`)

    setTimeout(() => {
      this.connect()
    }, this.reconnectDelay * this.reconnectAttempts)
  }

  private handleMessage(message: WSMessage) {
    console.log('WebSocket message received:', message)

    // Notify listeners for specific event type
    const typeListeners = this.listeners.get(message.type)
    if (typeListeners) {
      typeListeners.forEach(callback => callback(message.data))
    }

    // Notify listeners for all events
    const allListeners = this.listeners.get('*')
    if (allListeners) {
      allListeners.forEach(callback => callback(message))
    }
  }

  subscribe(eventType: string, callback: (data: any) => void) {
    if (!this.listeners.has(eventType)) {
      this.listeners.set(eventType, new Set())
    }
    this.listeners.get(eventType)!.add(callback)

    // Return unsubscribe function
    return () => {
      const listeners = this.listeners.get(eventType)
      if (listeners) {
        listeners.delete(callback)
      }
    }
  }

  // Convenience methods for specific event types
  onTicketCreated(callback: (data: TicketWSMessage['data']) => void) {
    return this.subscribe('TICKET_CREATED', callback)
  }

  onTicketUpdated(callback: (data: TicketWSMessage['data']) => void) {
    return this.subscribe('TICKET_UPDATED', callback)
  }

  onTicketAssigned(callback: (data: TicketWSMessage['data']) => void) {
    return this.subscribe('TICKET_ASSIGNED', callback)
  }

  onTicketCommented(callback: (data: TicketWSMessage['data']) => void) {
    return this.subscribe('TICKET_COMMENTED', callback)
  }

  onSLAWarning(callback: (data: SLAWSMessage['data']) => void) {
    return this.subscribe('SLA_WARNING', callback)
  }

  onSLABreached(callback: (data: SLAWSMessage['data']) => void) {
    return this.subscribe('SLA_BREACHED', callback)
  }

  send(message: any) {
    if (this.socket?.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify(message))
    } else {
      console.warn('WebSocket is not connected')
    }
  }

  get isConnected() {
    return this.socket?.readyState === WebSocket.OPEN
  }
}

// Singleton instance
export const wsService = new WebSocketService()

// React hook for WebSocket
export const useWebSocket = () => {
  const isAuthenticated = useAuthStore(state => state.isAuthenticated)

  // Auto-connect when authenticated (with useEffect to prevent multiple calls)
  useEffect(() => {
    if (isAuthenticated && !wsService.isConnected) {
      wsService.connect()
    }
    
    return () => {
      // Cleanup on unmount or when authentication changes
      if (!isAuthenticated) {
        wsService.disconnect()
      }
    }
  }, [isAuthenticated])

  return {
    connect: () => wsService.connect(),
    disconnect: () => wsService.disconnect(),
    subscribe: (eventType: string, callback: (data: any) => void) => 
      wsService.subscribe(eventType, callback),
    onTicketCreated: (callback: (data: any) => void) => 
      wsService.onTicketCreated(callback),
    onTicketUpdated: (callback: (data: any) => void) => 
      wsService.onTicketUpdated(callback),
    onTicketAssigned: (callback: (data: any) => void) => 
      wsService.onTicketAssigned(callback),
    onTicketCommented: (callback: (data: any) => void) => 
      wsService.onTicketCommented(callback),
    onSLAWarning: (callback: (data: any) => void) => 
      wsService.onSLAWarning(callback),
    onSLABreached: (callback: (data: any) => void) => 
      wsService.onSLABreached(callback),
    isConnected: wsService.isConnected,
  }
}

export default wsService
