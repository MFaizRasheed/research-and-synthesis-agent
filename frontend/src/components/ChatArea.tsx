import { useEffect, useRef } from 'react'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  status?: 'pending' | 'running' | 'completed' | 'failed'
}

interface ChatAreaProps {
  messages: Message[]
}

function LoadingDots() {
  return (
    <div className="flex gap-1">
      <span className="w-2 h-2 bg-text-muted rounded-full animate-bounce-dot" style={{ animationDelay: '0ms' }} />
      <span className="w-2 h-2 bg-text-muted rounded-full animate-bounce-dot" style={{ animationDelay: '150ms' }} />
      <span className="w-2 h-2 bg-text-muted rounded-full animate-bounce-dot" style={{ animationDelay: '300ms' }} />
    </div>
  )
}

function StatusBadge({ status }: { status: Message['status'] }) {
  const config = {
    pending: { bg: 'bg-text-muted/20', text: 'text-text-muted', label: 'Pending' },
    running: { bg: 'bg-warning/20', text: 'text-warning', label: 'Running' },
    completed: { bg: 'bg-success/20', text: 'text-success', label: 'Completed' },
    failed: { bg: 'bg-error/20', text: 'text-error', label: 'Failed' }
  }

  const c = config[status || 'pending']

  return (
    <span className={`text-xs px-2 py-0.5 rounded-full ${c.bg} ${c.text}`}>
      {c.label}
    </span>
  )
}

export default function ChatArea({ messages }: ChatAreaProps) {
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <div className="flex-1 overflow-y-auto space-y-4 py-4">
      {messages.map((message) => (
        <div
          key={message.id}
          className={`animate-slide-up ${
            message.role === 'user'
              ? 'ml-auto max-w-[80%]'
              : 'mr-auto max-w-[80%]'
          }`}
        >
          <div
            className={`rounded-2xl px-4 py-3 ${
              message.role === 'user'
                ? 'bg-accent-gold text-bg-primary'
                : 'bg-bg-secondary text-text-primary'
            }`}
          >
            {message.role === 'assistant' && message.status === 'running' ? (
              <div className="flex items-center gap-3">
                <LoadingDots />
                <span className="text-text-secondary text-sm">Research in progress...</span>
              </div>
            ) : (
              <p className="whitespace-pre-wrap">{message.content}</p>
            )}
          </div>

          <div className={`flex items-center gap-2 mt-1 ${
            message.role === 'user' ? 'justify-end' : 'justify-start'
          }`}>
            {message.role === 'assistant' && message.status && (
              <StatusBadge status={message.status} />
            )}
            <span className="text-xs text-text-muted">
              {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </span>
          </div>
        </div>
      ))}
      <div ref={bottomRef} />
    </div>
  )
}