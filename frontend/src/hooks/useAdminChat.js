import { useState, useCallback } from 'react'
import { adminApi } from '../services/api'
import toast from 'react-hot-toast'

const INITIAL_MESSAGE = {
  role: 'agent',
  content: "👋 Hi! I'm your **Team Onboarding Agent**.\n\nTry:\n• `Add Priya as Frontend Intern`\n• `Remove Priya`\n• `help` for all commands",
  timestamp: new Date().toISOString(),
}

export function useAdminChat() {
  const [messages, setMessages] = useState([INITIAL_MESSAGE])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [sessionId] = useState(() => `session_${Date.now()}`)

  const addMessage = useCallback((role, content, data = null) => {
    setMessages((prev) => [
      ...prev,
      { role, content, timestamp: new Date().toISOString(), data },
    ])
  }, [])

  const sendCommand = useCallback(async (command) => {
    if (!command.trim() || isLoading) return

    addMessage('user', command)
    setInput('')
    setIsLoading(true)

    try {
      const { data } = await adminApi.sendCommand(command, sessionId)
      addMessage('agent', data.message, data.data)

      if (data.action === 'add' && data.data?.employee_id) {
        toast.success('Employee added successfully!')
      } else if (data.action === 'remove') {
        toast.success('Employee offboarded.')
      }
    } catch (err) {
      const msg = err.response?.data?.detail || 'Something went wrong. Is the backend running?'
      addMessage('agent', `❌ Error: ${msg}`)
      toast.error('Command failed')
    } finally {
      setIsLoading(false)
    }
  }, [isLoading, sessionId, addMessage])

  return { messages, input, setInput, sendCommand, isLoading, sessionId }
}
