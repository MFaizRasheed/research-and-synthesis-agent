import { Search } from 'lucide-react'

export default function EmptyState() {
  return (
    <div className="flex-1 flex flex-col items-center justify-center text-center py-16">
      <div className="w-16 h-16 rounded-2xl bg-bg-secondary flex items-center justify-center mb-4">
        <Search className="w-8 h-8 text-text-muted" />
      </div>
      <h2 className="font-display text-xl font-semibold text-text-primary mb-2">
        Start a conversation
      </h2>
      <p className="text-text-secondary max-w-sm">
        Enter a research topic and I'll search the web, gather sources, and create a comprehensive report.
      </p>
    </div>
  )
}