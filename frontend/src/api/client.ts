const API_BASE = '/api'
const WS_BASE = (window.location.protocol === 'https:' ? 'wss:' : 'ws:') + '//' + window.location.host

export interface ResearchRequest {
  topic: string
  style_guide: 'default' | 'newsletter' | 'academic'
  fetch_full_content: boolean
  search_provider: 'tavily' | 'duckduckgo' | 'serper'
}

export interface ResearchResponse {
  task_id: string
  status: string
  message: string
  created_at: string
}

export interface ResearchStatus {
  task_id: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  topic: string
  style_guide: string
  created_at: string
  completed_at?: string
  error?: string
}

export interface ResearchResult {
  task_id: string
  status: string
  topic: string
  style_guide: string
  created_at: string
  completed_at?: string
  markdown_path?: string
  html_path?: string
  pdf_path?: string
  json_path?: string
  final_report?: string
  research_plan?: string
  search_results_count?: number
  error?: string
}

export interface WebSocketMessage {
  type: 'progress' | 'status_change' | 'pong'
  task_id?: string
  data: any
  timestamp: string
}

async function fetchJSON<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers
    }
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Request failed' }))
    throw new Error(error.detail || `HTTP ${response.status}`)
  }

  return response.json()
}

export const api = {
  async healthCheck() {
    return fetchJSON<{ status: string; timestamp: string }>(`${API_BASE}/health`)
  },

  async createResearchTask(request: ResearchRequest): Promise<ResearchResponse> {
    // Store in localStorage for the tasks panel
    const stored = localStorage.getItem('research_tasks')
    const tasks = stored ? JSON.parse(stored) : []

    const response = await fetchJSON<ResearchResponse>(`${API_BASE}/research`, {
      method: 'POST',
      body: JSON.stringify(request)
    })

    // Add to local storage
    tasks.unshift({
      task_id: response.task_id,
      topic: request.topic,
      status: 'pending',
      created_at: response.created_at
    })
    localStorage.setItem('research_tasks', JSON.stringify(tasks))

    return response
  },

  async getResearchStatus(taskId: string): Promise<ResearchStatus> {
    return fetchJSON<ResearchStatus>(`${API_BASE}/research/${taskId}`)
  },

  async getResearchResult(taskId: string): Promise<ResearchResult> {
    return fetchJSON<ResearchResult>(`${API_BASE}/research/${taskId}/result`)
  }
}

// WebSocket client for real-time updates
type ProgressCallback = (message: WebSocketMessage) => void

class WebSocketClient {
  private ws: WebSocket | null = null
  private listeners: Map<string, Set<ProgressCallback>> = new Map()
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 3000

  connect(taskId?: string): void {
    const url = taskId ? `${WS_BASE}/api/ws/${taskId}` : `${WS_BASE}/api/ws`
    this.ws = new WebSocket(url)

    this.ws.onopen = () => {
      console.log('WebSocket connected', taskId ? `for task: ${taskId}` : '')
      this.reconnectAttempts = 0
    }

    this.ws.onmessage = (event) => {
      try {
        const message: WebSocketMessage = JSON.parse(event.data)
        this.notifyListeners(message)
      } catch (e) {
        console.error('Failed to parse WebSocket message:', e)
      }
    }

    this.ws.onclose = () => {
      console.log('WebSocket disconnected')
      this.attemptReconnect(taskId)
    }

    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error)
    }
  }

  disconnect(): void {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  onProgress(taskId: string, callback: ProgressCallback): void {
    if (!this.listeners.has(taskId)) {
      this.listeners.set(taskId, new Set())
    }
    this.listeners.get(taskId)!.add(callback)
  }

  offProgress(taskId: string, callback: ProgressCallback): void {
    this.listeners.get(taskId)?.delete(callback)
  }

  private notifyListeners(message: WebSocketMessage): void {
    if (message.task_id) {
      this.listeners.get(message.task_id)?.forEach(callback => callback(message))
    }
    // Also notify global listeners
    this.listeners.get('*')?.forEach(callback => callback(message))
  }

  private attemptReconnect(taskId?: string): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts && taskId) {
      this.reconnectAttempts++
      console.log(`Reconnecting... attempt ${this.reconnectAttempts}`)
      setTimeout(() => this.connect(taskId), this.reconnectDelay)
    }
  }
}

export const wsClient = new WebSocketClient()