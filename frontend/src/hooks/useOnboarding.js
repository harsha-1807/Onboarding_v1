import { useState, useCallback, useEffect } from 'react'
import { employeeApi } from '../services/api'
import toast from 'react-hot-toast'

const STEP_FIELDS = {
  1: 'name',
  2: 'phone',
  3: 'bank_account',
  4: 'bank_ifsc',
  5: 'github_username',
}

export function useOnboarding(employeeId) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [currentStep, setCurrentStep] = useState(0)
  const [isComplete, setIsComplete] = useState(false)
  const [employee, setEmployee] = useState(null)

  const addMessage = useCallback((role, content) => {
    setMessages((prev) => [...prev, { role, content, timestamp: new Date().toISOString() }])
  }, [])

  const submitStep = useCallback(async (step, data) => {
    setIsLoading(true)
    try {
      const { data: result } = await employeeApi.submitStep(employeeId, step, data)
      addMessage('agent', result.message)

      if (result.complete) {
        setIsComplete(true)
        setEmployee(result.employee)
        toast.success('Onboarding complete! 🎉')
      } else if (result.next_step !== null && result.next_step !== undefined) {
        setCurrentStep(result.next_step)
      }
    } catch (err) {
      const msg = err.response?.data?.detail || 'Something went wrong. Please try again.'
      addMessage('agent', `❌ ${msg}`)
      toast.error('Step failed')
    } finally {
      setIsLoading(false)
    }
  }, [employeeId, addMessage])

  // Initialize onboarding
  useEffect(() => {
    if (!employeeId) return
    submitStep(0, {})
  }, [employeeId])

  const handleSend = useCallback(async (text) => {
    if (!text.trim() || isLoading || isComplete) return

    addMessage('user', text)
    setInput('')

    const field = STEP_FIELDS[currentStep]
    const data = field ? { [field]: text.trim() } : { value: text.trim() }

    await submitStep(currentStep, data)
  }, [currentStep, isLoading, isComplete, addMessage, submitStep])

  const progress = Math.round((currentStep / 6) * 100)

  return {
    messages,
    input,
    setInput,
    handleSend,
    isLoading,
    isComplete,
    employee,
    currentStep,
    progress,
  }
}
