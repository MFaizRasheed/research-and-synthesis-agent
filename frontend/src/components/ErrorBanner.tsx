import { X, AlertCircle } from 'lucide-react'

interface ErrorBannerProps {
  message: string
  onClose: () => void
}

export default function ErrorBanner({ message, onClose }: ErrorBannerProps) {
  return (
    <div className="bg-error/10 border border-error/30 rounded-lg mx-4 mt-4 p-3 flex items-center gap-3 animate-slide-up">
      <AlertCircle className="w-5 h-5 text-error flex-shrink-0" />
      <p className="text-error text-sm flex-1">{message}</p>
      <button
        onClick={onClose}
        className="text-text-muted hover:text-error transition-colors"
      >
        <X className="w-4 h-4" />
      </button>
    </div>
  )
}