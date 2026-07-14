import { MessageSquare, Activity, X } from 'lucide-react'

interface HeaderProps {
  apiStatus: 'online' | 'offline'
  onShowTasks: () => void
  showTasks: boolean
}

export default function Header({ apiStatus, onShowTasks, showTasks }: HeaderProps) {
  return (
    <header className="sticky top-0 z-50 backdrop-blur-md bg-bg-primary/80 border-b border-border-color">
      <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-accent-gold flex items-center justify-center">
            <MessageSquare className="w-5 h-5 text-bg-primary" />
          </div>
          <h1 className="font-display text-xl font-semibold text-text-primary">
            Research Agent
          </h1>
        </div>

        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 text-sm">
            <Activity className={`w-4 h-4 ${apiStatus === 'online' ? 'text-success' : 'text-error'}`} />
            <span className={apiStatus === 'online' ? 'text-success' : 'text-error'}>
              API {apiStatus}
            </span>
          </div>

          <button
            onClick={onShowTasks}
            className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
              showTasks
                ? 'bg-accent-gold text-bg-primary'
                : 'bg-bg-secondary text-text-secondary hover:text-text-primary border border-border-color'
            }`}
          >
            {showTasks ? <X className="w-4 h-4" /> : null}
            {showTasks ? 'Close' : 'Tasks'}
          </button>
        </div>
      </div>
    </header>
  )
}