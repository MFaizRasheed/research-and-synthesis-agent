import { useState, useEffect } from 'react'
import Header from './components/Header'
import ChatArea from './components/ChatArea'
import ChatInput from './components/ChatInput'
import TasksPanel from './components/TasksPanel'
import EmptyState from './components/EmptyState'
import ErrorBanner from './components/ErrorBanner'
import { api } from './api/client'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  taskId?: string
  status?: 'pending' | 'running' | 'completed' | 'failed'
}

function App() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [apiStatus, setApiStatus] = useState<'online' | 'offline'>('offline')
  const [showTasks, setShowTasks] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [tasks, setTasks] = useState<Array<{task_id: string; topic: string; status: string; created_at: string}>>([])

  // Poll API health
  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await fetch('/api/health')
        if (res.ok) {
          setApiStatus('online')
        } else {
          setApiStatus('offline')
        }
      } catch {
        setApiStatus('offline')
      }
    }

    checkHealth()
    const interval = setInterval(checkHealth, 30000)
    return () => clearInterval(interval)
  }, [])

  const handleSend = async () => {
    if (!input.trim() || isLoading || apiStatus === 'offline') return

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input.trim(),
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsLoading(true)
    setError(null)

    try {
      const response = await api.createResearchTask({
        topic: input.trim(),
        style_guide: 'default',
        fetch_full_content: false,
        search_provider: 'tavily'
      })

      const taskId = response.task_id

      // Add placeholder for assistant response
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'Research task started...',
        timestamp: new Date(),
        taskId,
        status: 'pending'
      }

      setMessages(prev => [...prev, assistantMessage])

      // Poll for status
      await pollTaskStatus(taskId, assistantMessage.id)

    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start research task')
      setMessages(prev => prev.slice(0, -1))
    } finally {
      setIsLoading(false)
    }
  }

  const pollTaskStatus = async (taskId: string, messageId: string) => {
    const checkStatus = async () => {
      try {
        const status = await api.getResearchStatus(taskId)

        setMessages(prev => prev.map(m =>
          m.id === messageId
            ? { ...m, status: status.status as Message['status'] }
            : m
        ))

        if (status.status === 'completed') {
          const result = await api.getResearchResult(taskId)

          setMessages(prev => prev.map(m =>
            m.id === messageId
              ? {
                  ...m,
                  content: result.final_report || 'Research completed!',
                  status: 'completed'
                }
              : m
          ))

          // Refresh tasks list
          loadTasks()
          return true
        } else if (status.status === 'failed') {
          setMessages(prev => prev.map(m =>
            m.id === messageId
              ? {
                  ...m,
                  content: `Research failed: ${status.error || 'Unknown error'}`,
                  status: 'failed'
                }
              : m
          ))
          return true
        }

        return false
      } catch {
        return false
      }
    }

    // Poll every 2 seconds
    const interval = setInterval(async () => {
      const done = await checkStatus()
      if (done) {
        clearInterval(interval)
      }
    }, 2000)

    // Initial check
    await checkStatus()
  }

  const loadTasks = async () => {
    try {
      // Get tasks from localStorage for now (in production, this would be an API call)
      const stored = localStorage.getItem('research_tasks')
      if (stored) {
        setTasks(JSON.parse(stored))
      }
    } catch {
      // Ignore errors
    }
  }

  const handleShowTasks = () => {
    setShowTasks(!showTasks)
    if (!showTasks) {
      loadTasks()
    }
  }

  return (
    <div className="min-h-screen flex flex-col animate-fade-in">
      <Header
        apiStatus={apiStatus}
        onShowTasks={handleShowTasks}
        showTasks={showTasks}
      />

      {error && <ErrorBanner message={error} onClose={() => setError(null)} />}

      <main className="flex-1 flex max-w-6xl w-full mx-auto p-4 gap-6">
        <div className="flex-1 flex flex-col">
          {messages.length === 0 ? (
            <EmptyState />
          ) : (
            <ChatArea messages={messages} />
          )}

          <ChatInput
            value={input}
            onChange={setInput}
            onSend={handleSend}
            isLoading={isLoading}
            disabled={apiStatus === 'offline'}
          />
        </div>

        <TasksPanel
          isOpen={showTasks}
          onClose={() => setShowTasks(false)}
          tasks={tasks}
        />
      </main>
    </div>
  )
}

export default App