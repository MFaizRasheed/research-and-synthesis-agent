import { FileText, Clock, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'

interface Task {
  task_id: string
  topic: string
  status: string
  created_at: string
}

interface TasksPanelProps {
  isOpen: boolean
  onClose: () => void
  tasks: Task[]
}

function StatusIcon({ status }: { status: string }) {
  switch (status) {
    case 'completed':
      return <CheckCircle className="w-4 h-4 text-success" />
    case 'failed':
      return <AlertCircle className="w-4 h-4 text-error" />
    case 'running':
      return <Loader2 className="w-4 h-4 text-warning animate-spin" />
    default:
      return <Clock className="w-4 h-4 text-text-muted" />
  }
}

function StatusBadge({ status }: { status: string }) {
  const config = {
    pending: { bg: 'bg-text-muted/20', text: 'text-text-muted', label: 'Pending' },
    running: { bg: 'bg-warning/20', text: 'text-warning', label: 'Running' },
    completed: { bg: 'bg-success/20', text: 'text-success', label: 'Completed' },
    failed: { bg: 'bg-error/20', text: 'text-error', label: 'Failed' }
  }

  const c = config[status as keyof typeof config] || config.pending

  return (
    <span className={`text-xs px-2 py-0.5 rounded-full ${c.bg} ${c.text}`}>
      {c.label}
    </span>
  )
}

export default function TasksPanel({ isOpen, onClose, tasks }: TasksPanelProps) {
  if (!isOpen) return null

  return (
    <aside className="w-80 flex-shrink-0 animate-slide-up">
      <div className="bg-bg-secondary rounded-xl border border-border-color overflow-hidden h-full">
        <div className="p-4 border-b border-border-color flex items-center justify-between">
          <h2 className="font-semibold text-text-primary">Research Tasks</h2>
          <button
            onClick={onClose}
            className="text-text-muted hover:text-text-primary transition-colors"
          >
            ×
          </button>
        </div>

        <div className="overflow-y-auto max-h-[calc(100vh-200px)]">
          {tasks.length === 0 ? (
            <div className="p-8 text-center text-text-muted">
              <FileText className="w-8 h-8 mx-auto mb-2 opacity-50" />
              <p className="text-sm">No research tasks yet</p>
            </div>
          ) : (
            <ul className="divide-y divide-border-color">
              {tasks.map((task) => (
                <li key={task.task_id} className="p-4 hover:bg-bg-tertiary/50 transition-colors">
                  <div className="flex items-start gap-3">
                    <StatusIcon status={task.status} />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm text-text-primary truncate mb-1">
                        {task.topic}
                      </p>
                      <div className="flex items-center gap-2">
                        <StatusBadge status={task.status} />
                        <span className="text-xs text-text-muted">
                          {new Date(task.created_at).toLocaleDateString()}
                        </span>
                      </div>
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </aside>
  )
}