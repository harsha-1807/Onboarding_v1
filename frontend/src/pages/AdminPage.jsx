import { useState, useEffect, useCallback } from 'react'
import { Link } from 'react-router-dom'
import { Users, Clock, UserCheck, LayoutDashboard, RefreshCw, Bot, Zap } from 'lucide-react'
import toast from 'react-hot-toast'
import ChatInterface from '../components/ChatInterface'
import EmployeeCard from '../components/EmployeeCard'
import AuditLogTable from '../components/AuditLogTable'
import { useAdminChat } from '../hooks/useAdminChat'
import { dashboardApi, demoApi } from '../services/api'

function StatCard({ icon: Icon, label, value, color }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4">
      <div className="flex items-center gap-3">
        <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${color}`}>
          <Icon className="w-5 h-5" />
        </div>
        <div>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
          <p className="text-xs text-gray-500">{label}</p>
        </div>
      </div>
    </div>
  )
}

const QUICK_COMMANDS = [
  'Add Priya as Frontend Intern',
  'Add Rahul as Backend Engineer',
  'Remove Priya',
  'help',
]

export default function AdminPage() {
  const { messages, input, setInput, sendCommand, isLoading } = useAdminChat()
  const [stats, setStats] = useState(null)
  const [employees, setEmployees] = useState([])
  const [logs, setLogs] = useState([])
  const [refreshing, setRefreshing] = useState(false)

  const fetchDashboard = useCallback(async () => {
    try {
      const [statsRes, empRes, logRes] = await Promise.all([
        dashboardApi.getStats(),
        dashboardApi.getEmployees(),
        dashboardApi.getLogs({ limit: 8 }),
      ])
      setStats(statsRes.data)
      setEmployees(empRes.data)
      setLogs(logRes.data)
    } catch (err) {
      // Backend may not be running yet
    }
  }, [])

  useEffect(() => {
    fetchDashboard()
    const interval = setInterval(fetchDashboard, 5000)
    return () => clearInterval(interval)
  }, [fetchDashboard])

  const handleRefresh = async () => {
    setRefreshing(true)
    await fetchDashboard()
    setRefreshing(false)
  }

  const handleReset = async () => {
    if (!confirm('Reset all demo data? This removes all employees and logs.')) return
    try {
      await demoApi.reset()
      toast.success('Demo reset!')
      fetchDashboard()
    } catch {
      toast.error('Reset failed')
    }
  }

  const activeEmployees = employees.filter(e => e.status !== 'offboarded')

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between max-w-screen-xl mx-auto">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 bg-indigo-600 rounded-lg flex items-center justify-center">
              <Bot className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="font-bold text-gray-900">Onboarding Agent</h1>
              <p className="text-xs text-gray-500">Admin Console</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={handleRefresh}
              className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
              title="Refresh"
            >
              <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
            </button>
            <Link
              to="/dashboard"
              className="flex items-center gap-2 px-3 py-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <LayoutDashboard className="w-4 h-4" />
              Dashboard
            </Link>
            <button
              onClick={handleReset}
              className="flex items-center gap-2 px-3 py-2 text-sm text-red-600 hover:bg-red-50 rounded-lg transition-colors"
            >
              Reset Demo
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-screen-xl mx-auto p-6 flex gap-6 h-[calc(100vh-73px)]">
        {/* Left: Chat */}
        <div className="flex-1 flex flex-col bg-white rounded-2xl border border-gray-200 overflow-hidden min-w-0">
          <div className="px-4 py-3 border-b border-gray-100 flex items-center gap-2">
            <Zap className="w-4 h-4 text-indigo-600" />
            <span className="font-medium text-sm text-gray-700">Agent Chat</span>
            <span className="ml-auto text-xs text-gray-400">Type commands in natural language</span>
          </div>

          <ChatInterface
            messages={messages}
            onSend={sendCommand}
            isLoading={isLoading}
            inputValue={input}
            onInputChange={setInput}
            placeholder="Try: Add Priya as Frontend Intern"
          >
            <div className="flex flex-wrap gap-2 mb-1">
              {QUICK_COMMANDS.map((cmd) => (
                <button
                  key={cmd}
                  onClick={() => sendCommand(cmd)}
                  disabled={isLoading}
                  className="px-3 py-1 text-xs bg-indigo-50 text-indigo-600 rounded-full hover:bg-indigo-100 transition-colors disabled:opacity-50 border border-indigo-100"
                >
                  {cmd}
                </button>
              ))}
            </div>
          </ChatInterface>
        </div>

        {/* Right: Dashboard Panel */}
        <div className="w-80 flex flex-col gap-4 overflow-y-auto">
          {/* Stats */}
          <div className="grid grid-cols-2 gap-3">
            <StatCard icon={UserCheck} label="Active" value={stats?.active_employees ?? '—'} color="bg-green-100 text-green-600" />
            <StatCard icon={Clock} label="Pending" value={stats?.pending_employees ?? '—'} color="bg-yellow-100 text-yellow-600" />
            <StatCard icon={Users} label="Total" value={stats?.total_employees ?? '—'} color="bg-blue-100 text-blue-600" />
            <StatCard icon={Users} label="Offboarded" value={stats?.offboarded_employees ?? '—'} color="bg-red-100 text-red-600" />
          </div>

          {/* Employees */}
          <div className="bg-white rounded-xl border border-gray-200 p-4">
            <h2 className="font-semibold text-sm text-gray-700 mb-3">
              Employees ({activeEmployees.length})
            </h2>
            {activeEmployees.length === 0 ? (
              <p className="text-xs text-gray-400 text-center py-4">No employees yet.</p>
            ) : (
              <div className="space-y-3 max-h-64 overflow-y-auto">
                {activeEmployees.map((emp) => (
                  <EmployeeCard key={emp.id} employee={emp} />
                ))}
              </div>
            )}
          </div>

          {/* Recent Logs */}
          <div className="bg-white rounded-xl border border-gray-200 p-4 flex-1">
            <h2 className="font-semibold text-sm text-gray-700 mb-3">Recent Activity</h2>
            <AuditLogTable logs={logs.slice(0, 5)} />
          </div>
        </div>
      </div>
    </div>
  )
}
