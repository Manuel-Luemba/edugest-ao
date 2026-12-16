import axios from 'axios'

const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8002').replace(/\/$/, '')

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('edugest_token')
  const tenantSlug = localStorage.getItem('edugest_active_tenant') || 'esperanca'

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  if (tenantSlug) {
    config.headers['X-Tenant'] = tenantSlug
  }

  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      // If 401 on protected route, optional clear token
    }
    return Promise.reject(error)
  }
)

export default apiClient
