import { format } from 'date-fns'
import { CheckCircle, XCircle } from 'lucide-react'

const TOOL_COLORS = {
  github: 'bg-gray-100 text-gray-700',
  slack: 'bg-purple-100 text-purple-700',
  notion: 'bg-blue-100 text-blue-700',
  email: 'bg-orange-100 text-orange-700',
}

const ACTION_LABELS = {
  add: 'Added',
  remove: 'Removed',
  share: 'Shared',
  revoke: 'Revoked',
  send: 'Sent',
}

export default function AuditLogTable({ logs = [] }) {
  if (!logs.length) {
    return (
      <div className="text-center py-8 text-gray-400 text-sm">
        No activity yet. Actions will appear here.
      </div>
    )
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-gray-100">
            <th className="text-left py-2 px-3 text-xs font-medium text-gray-500 uppercase tracking-wide">Tool</th>
            <th className="text-left py-2 px-3 text-xs font-medium text-gray-500 uppercase tracking-wide">Action</th>
            <th className="text-left py-2 px-3 text-xs font-medium text-gray-500 uppercase tracking-wide">Status</th>
            <th className="text-left py-2 px-3 text-xs font-medium text-gray-500 uppercase tracking-wide">Details</th>
            <th className="text-left py-2 px-3 text-xs font-medium text-gray-500 uppercase tracking-wide">Time</th>
          </tr>
        </thead>
        <tbody>
          {logs.map((log) => (
            <tr key={log.id} className="border-b border-gray-50 hover:bg-gray-50">
              <td className="py-2.5 px-3">
                <span className={`inline-flex px-2 py-0.5 rounded text-xs font-medium capitalize ${TOOL_COLORS[log.tool] || 'bg-gray-100 text-gray-700'}`}>
                  {log.tool}
                </span>
              </td>
              <td className="py-2.5 px-3 text-gray-700 capitalize">
                {ACTION_LABELS[log.action] || log.action}
              </td>
              <td className="py-2.5 px-3">
                {log.status === 'success' ? (
                  <span className="flex items-center gap-1 text-green-600">
                    <CheckCircle className="w-3.5 h-3.5" /> Success
                  </span>
                ) : (
                  <span className="flex items-center gap-1 text-red-500">
                    <XCircle className="w-3.5 h-3.5" /> Failed
                  </span>
                )}
              </td>
              <td className="py-2.5 px-3 text-gray-500 max-w-xs truncate">{log.details || '—'}</td>
              <td className="py-2.5 px-3 text-gray-400 whitespace-nowrap">
                {format(new Date(log.created_at), 'MMM d, HH:mm')}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
