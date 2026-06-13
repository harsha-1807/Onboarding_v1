const ROLE_CONFIG = {
  frontend_intern: { label: 'Frontend Intern', color: 'bg-blue-100 text-blue-700' },
  backend_engineer: { label: 'Backend Engineer', color: 'bg-purple-100 text-purple-700' },
  hr_manager: { label: 'HR Manager', color: 'bg-green-100 text-green-700' },
}

export default function RoleBadge({ role }) {
  const config = ROLE_CONFIG[role] || { label: role, color: 'bg-gray-100 text-gray-700' }
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${config.color}`}>
      {config.label}
    </span>
  )
}
