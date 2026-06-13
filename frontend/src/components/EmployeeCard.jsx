import { Github, Slack, FileText, Mail } from 'lucide-react'
import RoleBadge from './RoleBadge'
import StatusBadge from './StatusBadge'
import { format } from 'date-fns'

export default function EmployeeCard({ employee }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between mb-3">
        <div>
          <h3 className="font-semibold text-gray-900">{employee.name || 'Unnamed'}</h3>
          <p className="text-sm text-gray-500">{employee.email}</p>
        </div>
        <StatusBadge status={employee.status} />
      </div>

      <div className="mb-3">
        <RoleBadge role={employee.role} />
      </div>

      <div className="flex gap-3 text-xs text-gray-500">
        {employee.github_username && (
          <span className="flex items-center gap-1">
            <Github className="w-3 h-3" />
            {employee.github_username}
          </span>
        )}
        {employee.slack_user_id && (
          <span className="flex items-center gap-1">
            <Slack className="w-3 h-3" />
            Connected
          </span>
        )}
      </div>

      <p className="text-xs text-gray-400 mt-3">
        Added {format(new Date(employee.created_at), 'MMM d, yyyy')}
      </p>
    </div>
  )
}
