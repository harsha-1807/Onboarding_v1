import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    console.error('API Error:', err.response?.data || err.message)
    return Promise.reject(err)
  }
)

export const adminApi = {
  sendCommand: (command, sessionId = 'default') =>
    api.post('/admin/command', { command, session_id: sessionId }),
}

export const employeeApi = {
  getEmployee: (id) => api.get(`/employee/${id}`),
  submitStep: (id, step, data) => api.post(`/employee/${id}/step`, { step, data }),
}

export const dashboardApi = {
  getStats: () => api.get('/dashboard/stats'),
  getEmployees: (status) => api.get('/dashboard/employees', { params: status ? { status } : {} }),
  getLogs: (params) => api.get('/dashboard/logs', { params }),
  getRoles: () => api.get('/dashboard/roles'),
}

export const demoApi = {
  reset: () => api.post('/demo/reset'),
}

export default api
