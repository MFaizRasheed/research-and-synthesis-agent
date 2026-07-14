import { useRef, useEffect } from 'react'
import { Send, Loader2 } from 'lucide-react'

interface ChatInputProps {
  value: string
  onChange: (value: string) => void
  onSend: () => void
  isLoading: boolean
  disabled: boolean
}

const MAX_CHARS = 5000

export default function ChatInput({ value, onChange, onSend, isLoading, disabled }: ChatInputProps) {
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 150)}px`
    }
  }, [value])

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      onSend()
    }
  }

  const isDisabled = disabled || isLoading || !value.trim()

  return (
    <div className="border-t border-border-color pt-4 pb-2">
      <div className="flex items-end gap-3">
        <div className="flex-1 relative">
          <textarea
            ref={textareaRef}
            value={value}
            onChange={(e) => onChange(e.target.value.slice(0, MAX_CHARS))}
            onKeyDown={handleKeyDown}
            placeholder={disabled ? 'API is offline' : 'Enter your research topic...'}
            disabled={disabled || isLoading}
            rows={1}
            className="w-full input-field resize-none min-h-[48px] max-h-[150px] pr-12"
          />
          <div className="absolute bottom-2 right-3 text-xs text-text-muted">
            {value.length} / {MAX_CHARS}
          </div>
        </div>

        <button
          onClick={onSend}
          disabled={isDisabled}
          className="btn-primary h-12 w-12 flex items-center justify-center p-0"
        >
          {isLoading ? (
            <Loader2 className="w-5 h-5 animate-spin" />
          ) : (
            <Send className="w-5 h-5" />
          )}
        </button>
      </div>

      <p className="text-xs text-text-muted mt-2 text-center">
        Press Enter to send, Shift+Enter for new line
      </p>
    </div>
  )
}