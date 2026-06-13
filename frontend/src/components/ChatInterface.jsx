import { useEffect, useRef } from 'react'
import { Bot, User, Loader2 } from 'lucide-react'
import { format } from 'date-fns'

function renderMarkdown(text) {
  if (!text) return ''
  return text
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/`(.+?)`/g, '<code>$1</code>')
    .replace(/\n/g, '<br/>')
    .replace(/•\s/g, '• ')
}

function ChatBubble({ message }) {
  const isAgent = message.role === 'agent'
  return (
    <div className={`flex gap-3 ${isAgent ? 'justify-start' : 'justify-end'}`}>
      {isAgent && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center mt-1">
          <Bot className="w-4 h-4 text-indigo-600" />
        </div>
      )}
      <div className={isAgent ? 'chat-bubble-agent' : 'chat-bubble-user'}>
        <div
          className="chat-markdown text-sm leading-relaxed"
          dangerouslySetInnerHTML={{ __html: renderMarkdown(message.content) }}
        />
        {message.timestamp && (
          <p className={`text-xs mt-1 ${isAgent ? 'text-gray-400' : 'text-indigo-200'}`}>
            {format(new Date(message.timestamp), 'HH:mm')}
          </p>
        )}
      </div>
      {!isAgent && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-indigo-600 flex items-center justify-center mt-1">
          <User className="w-4 h-4 text-white" />
        </div>
      )}
    </div>
  )
}

function TypingIndicator() {
  return (
    <div className="flex gap-3 justify-start">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center">
        <Bot className="w-4 h-4 text-indigo-600" />
      </div>
      <div className="chat-bubble-agent flex items-center gap-1 py-4">
        <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
        <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
        <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
      </div>
    </div>
  )
}

export default function ChatInterface({
  messages = [],
  onSend,
  isLoading = false,
  inputValue,
  onInputChange,
  placeholder = 'Type a message...',
  disabled = false,
  children,
}) {
  const bottomRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  useEffect(() => {
    if (!isLoading) inputRef.current?.focus()
  }, [isLoading])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      if (inputValue?.trim() && !isLoading && !disabled) {
        onSend(inputValue.trim())
      }
    }
  }

  return (
    <div className="flex flex-col h-full">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((msg, i) => (
          <ChatBubble key={i} message={msg} />
        ))}
        {isLoading && <TypingIndicator />}
        <div ref={bottomRef} />
      </div>

      {/* Optional slot (e.g. quick replies) */}
      {children && <div className="px-4 pb-2">{children}</div>}

      {/* Input */}
      <div className="border-t border-gray-200 p-4 bg-white">
        <div className="flex gap-2">
          <input
            ref={inputRef}
            type="text"
            value={inputValue || ''}
            onChange={(e) => onInputChange?.(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            disabled={isLoading || disabled}
            className="flex-1 px-4 py-2.5 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent text-sm disabled:opacity-50 disabled:bg-gray-50"
          />
          <button
            onClick={() => onSend?.(inputValue?.trim())}
            disabled={!inputValue?.trim() || isLoading || disabled}
            className="px-4 py-2.5 bg-indigo-600 text-white rounded-xl hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center gap-2 text-sm font-medium"
          >
            {isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : 'Send'}
          </button>
        </div>
      </div>
    </div>
  )
}
