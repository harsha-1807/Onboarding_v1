import { useState, useEffect, useCallback } from 'react'
import { Link } from 'react-router-dom'
import { ArrowLeft, Users, UserCheck, Clock, UserX, RefreshCw, Filter } from 'lucide-react'
import EmployeeCard from '../components/EmployeeCard'
import AuditLogTable from '../components/AuditLogTable'
import { dashboardApi } from '../services/api'

function StatCard({ icon: Icon, label, value, color, bgColor }) {
  return (
    <div className={`rounded-xl p-5 ${bgColor}`}>
      <div className="flex items-center gap-3">
        <div className={`w-10 h-10 rounded-lg flex items-center justify-center bg-white/60`}>
          <Icon className={`w-5 h-5 ${color}`} />
        </div>
        <div>
          <p className={`text-3xl font-bold ${color}`}>{value}</p>
          <p className={`text-sm ${color} opacity-80`}>{label}</p>
        </div>
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const [stats, setStats] = useState(null)
  const [employees, setEmployees] = useState([])
  const [logs, setLogs] = useState([])
  const [roles, setRoles] = useState([])
  const [statusFilter, setStatusFilter] = useState('')
  const [toolFilter, setToolFilter] = useState('')
  const [refreshing, setRefreshing] = useState(false)

  const fetchData = useCallback(async () => {
    try {
      const [statsRes, empRes, logRes, rolesRes] = await Promise.all([
        dashboardApi.getStats(),
        dashboardApi.getEmployees(statusFilter || undefined),
        dashboardApi.getLogs({ limit: 50, tool: toolFilter || undefined }),
        dashboardApi.getRoles(),
      ])
      setStats(statsRes.data)
      setEmployees(empRes.data)
      setLogs(logRes.data)
      setRoles(rolesRes.data)
    } catch (err) {
      console.error('Dashboard fetch error:', err)
    }
  }, [statusFilter, toolFilter])

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 8000)
    return () => clearInterval(interval)
  }, [fetchData])

  const handleRefresh = async () => {
    setRefreshing(true)
    await fetchData()
    setTimeout(() => setRefreshing(false), 500)
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4 sticky top-0 z-10">
        <div className="max-w-screen-xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/" className="flex items-center gap-2 text-gray-500 hover:text-gray-700 transition-colors">
              <ArrowLeft className="w-4 h-4" />
              <span className="text-sm">Back to Agent</span>
            </Link>
            <span className="text-gray-200">|</span>
            <h1 className="font-bold text-gray-900">Dashboard</h1>
          </div>
          <button
            onClick={handleRefresh}
            className="flex items-center gap-2 px-3 py-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>
      </header>

      <div className="max-w-screen-xl mx-auto p-6 space-y-6">
        {/* Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard icon={Users} label="Total Employees" value={stats?.total_employees ?? '—'} color="text-blue-700" bgColor="bg-blue-50" />
          <StatCard icon={UserCheck} label="Active" value={stats?.active_employees ?? '—'} color="text-green-700" bgColor="bg-green-50" />
          <StatCard icon={Clock} label="Pending" value={stats?.pending_employees ?? '—'} color="text-yellow-700" bgColor="bg-yellow-50" />
          <StatCard icon={UserX} label="Offboarded" value={stats?.offboarded_employees ?? '—'} color="text-red-700" bgColor="bg-red-50" />
        </div>

        {/* Role Configuration */}
        {roles.length > 0 && (
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="font-semibold text-gray-900 mb-4">Role Access Matrix</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {roles.map((role) => (
                <div key={role.id} className="border border-gray-100 rounded-lg p-4">
                  <h3 className="font-medium text-gray-800 mb-3">{role.name}</h3>
                  <div className="space-y-2 text-xs text-gray-600">
                    <div>
                      <span className="font-medium text-gray-500 uppercase tracking-wide text-[10px]">GitHub</span>
                      <div className="flex flex-wrap gap-1 mt-1">
                        {role.github_teams.map(r => (
                          <span key={r} className="px-2 py-0.5 bg-gray-100 rounded text-gray-600">{r}</span>
                        ))}
                      </div>
                    </div>
                    <div>
                      <span className="font-medium text-gray-500 uppercase tracking-wide text-[10px]">Slack</span>
                      <div className="flex flex-wrap gap-1 mt-1">
                        {role.slack_channels.map(c => (
                          <span key={c} className="px-2 py-0.5 bg-purple-50 rounded text-purple-600">{c}</span>
                        ))}
                      </div>
                    </div>
                    <div>
                      <span className="font-medium text-gray-500 uppercase tracking-wide text-[10px]">Notion</span>
                      <div className="flex flex-wrap gap-1 mt-1">
                        {role.notion_pages.map(p => (
                          <span key={p} className="px-2 py-0.5 bg-blue-50 rounded text-blue-600">{p}</span>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Employees */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold text-gray-900">Employees</h2>
            <div className="flex gap-2">
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="text-sm border border-gray-200 rounded-lg px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                <option value="">All Status</option>
                <option value="active">Active</option>
                <option value="pending">Pending</option>
                <option value="offboarded">Offboarded</option>
              </select>
            </div>
          </div>
          {employees.length === 0 ? (
            <div className="text-center py-12 text-gray-400">
              <Users className="w-12 h-12 mx-auto mb-3 opacity-30" />
              <p>No employees found.</p>
              <p className="text-sm mt-1">
                <Link to="/" className="text-indigo-600 hover:underline">Add one from the agent →</Link>
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {employees.map((emp) => (
                <EmployeeCard key={emp.id} employee={emp} />
              ))}
            </div>
          )}
        </div>

        {/* Audit Log */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold text-gray-900">Audit Log</h2>
            <select
              value={toolFilter}
              onChange={(e) => setToolFilter(e.target.value)}
              className="text-sm border border-gray-200 rounded-lg px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              <option value="">All Tools</option>
              <option value="github">GitHub</option>
              <option value="slack">Slack</option>
              <option value="notion">Notion</option>
              <option value="email">Email</option>
            </select>
          </div>
          <AuditLogTable logs={logs} />
        </div>
      </div>
    </div>
  )
}
