import { useParams, Link } from 'react-router-dom'
import { Bot, CheckCircle, Github, Slack, FileText } from 'lucide-react'
import ChatInterface from '../components/ChatInterface'
import { useOnboarding } from '../hooks/useOnboarding'
import RoleBadge from '../components/RoleBadge'

const STEP_LABELS = [
  'Welcome',
  'Your Name',
  'Phone Number',
  'Bank Account',
  'IFSC Code',
  'GitHub Username',
  'Setting Up Access',
]

function ProgressBar({ progress, currentStep }) {
  return (
    <div className="px-6 py-4 bg-white border-b border-gray-100">
      <div className="flex items-center justify-between mb-2">
        <span className="text-sm font-medium text-gray-700">
          {currentStep < STEP_LABELS.length ? STEP_LABELS[currentStep] : 'Complete'}
        </span>
        <span className="text-sm text-gray-500">{Math.min(progress, 100)}%</span>
      </div>
      <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
        <div
          className="h-full bg-indigo-600 rounded-full transition-all duration-500"
          style={{ width: `${Math.min(progress, 100)}%` }}
        />
      </div>
      <div className="flex gap-1 mt-2">
        {STEP_LABELS.map((_, i) => (
          <div
            key={i}
            className={`flex-1 h-1 rounded-full transition-colors ${
              i < currentStep ? 'bg-indigo-600' : i === currentStep ? 'bg-indigo-300' : 'bg-gray-100'
            }`}
          />
        ))}
      </div>
    </div>
  )
}

function CompletionScreen({ employee }) {
  const ROLE_DISPLAY = {
    frontend_intern: 'Frontend Intern',
    backend_engineer: 'Backend Engineer',
    hr_manager: 'HR Manager',
  }

  return (
    <div className="flex flex-col items-center justify-center h-full text-center p-8">
      <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mb-6">
        <CheckCircle className="w-10 h-10 text-green-600" />
      </div>
      <h2 className="text-2xl font-bold text-gray-900 mb-2">You're all set! 🎉</h2>
      <p className="text-gray-500 mb-6">
        Welcome to the team, <strong>{employee?.name}</strong>! Your access has been provisioned.
      </p>

      {employee && (
        <div className="bg-gray-50 rounded-xl p-6 w-full max-w-sm text-left mb-6">
          <p className="text-sm font-medium text-gray-700 mb-3">Account Details</p>
          <div className="space-y-2 text-sm text-gray-600">
            <p><span className="text-gray-400">Email:</span> {employee.email}</p>
            <p><span className="text-gray-400">Role:</span> {ROLE_DISPLAY[employee.role] || employee.role}</p>
            {employee.github_username && (
              <p className="flex items-center gap-2">
                <Github className="w-4 h-4" />
                {employee.github_username}
              </p>
            )}
          </div>
        </div>
      )}

      <div className="flex flex-col gap-2 w-full max-w-sm text-sm text-gray-600">
        <div className="flex items-center gap-3 bg-white border border-gray-200 rounded-lg p-3">
          <Github className="w-5 h-5 text-gray-700" />
          <span>GitHub repositories access granted</span>
          <CheckCircle className="w-4 h-4 text-green-500 ml-auto" />
        </div>
        <div className="flex items-center gap-3 bg-white border border-gray-200 rounded-lg p-3">
          <Slack className="w-5 h-5 text-purple-600" />
          <span>Slack channels joined</span>
          <CheckCircle className="w-4 h-4 text-green-500 ml-auto" />
        </div>
        <div className="flex items-center gap-3 bg-white border border-gray-200 rounded-lg p-3">
          <FileText className="w-5 h-5 text-blue-600" />
          <span>Notion pages shared</span>
          <CheckCircle className="w-4 h-4 text-green-500 ml-auto" />
        </div>
      </div>

      <p className="text-xs text-gray-400 mt-6">
        Check your email for a welcome message with all the details.
      </p>
    </div>
  )
}

export default function OnboardingPage() {
  const { employeeId } = useParams()
  const { messages, input, setInput, handleSend, isLoading, isComplete, employee, currentStep, progress } = useOnboarding(employeeId)

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 flex items-center justify-center p-4">
      <div className="w-full max-w-lg bg-white rounded-2xl shadow-xl border border-gray-100 overflow-hidden flex flex-col" style={{ height: '90vh', maxHeight: '700px' }}>
        {/* Header */}
        <div className="flex items-center gap-3 px-6 py-4 bg-indigo-600">
          <div className="w-9 h-9 bg-white/20 rounded-full flex items-center justify-center">
            <Bot className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="font-bold text-white text-sm">Onboarding Assistant</h1>
            <p className="text-indigo-200 text-xs">Powered by Team Onboarding Agent</p>
          </div>
        </div>

        {/* Progress */}
        {!isComplete && <ProgressBar progress={progress} currentStep={currentStep} />}

        {/* Content */}
        {isComplete ? (
          <div className="flex-1 overflow-y-auto">
            <CompletionScreen employee={employee} />
          </div>
        ) : (
          <div className="flex-1 overflow-hidden">
            <ChatInterface
              messages={messages}
              onSend={handleSend}
              isLoading={isLoading}
              inputValue={input}
              onInputChange={setInput}
              placeholder="Type your answer..."
              disabled={isComplete}
            />
          </div>
        )}
      </div>
    </div>
  )
}
