import { defineStore } from 'pinia'
import apiClient from '@/api/client'
import { useTenantStore } from './tenant'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: JSON.parse(localStorage.getItem('edugest_user') || 'null'),
    token: localStorage.getItem('edugest_token') || null,
    loading: false,
    error: null,
  }),

  getters: {
    isAuthenticated: (state) => !!state.token,
    isSuperAdmin: (state) => state.user?.role === 'SUPERADMIN',
    isAdmin: (state) => state.user?.role === 'ADMIN' || state.user?.role === 'SUPERADMIN',
    isTeacher: (state) => state.user?.role === 'TEACHER',
    isStudent: (state) => state.user?.role === 'STUDENT',
    isParent: (state) => state.user?.role === 'PARENT',
    userRole: (state) => state.user?.role || 'GUEST',
  },

  actions: {
    async login(username, password) {
      this.loading = true
      this.error = null
      try {
        const res = await apiClient.post('/api/auth/login/', { username, password })
        this.token = res.data.access
        this.user = res.data.user

        localStorage.setItem('edugest_token', this.token)
        localStorage.setItem('edugest_user', JSON.stringify(this.user))

        // Also fetch school info if not public
        const tenantStore = useTenantStore()
        await tenantStore.fetchCurrentSchoolInfo()

        return this.user
      } catch (err) {
        this.error = err.response?.data?.detail || 'Erro ao realizar login. Verifique as credenciais.'
        throw err
      } finally {
        this.loading = false
      }
    },

    async quickDemoLogin(role) {
      const tenantStore = useTenantStore()
      if (role === 'SUPERADMIN') {
        await tenantStore.switchTenant('public')
        return await this.login('admin', 'admin')
      } else if (role === 'ADMIN') {
        await tenantStore.switchTenant('esperanca')
        return await this.login('diretor', '123456')
      } else if (role === 'TEACHER') {
        await tenantStore.switchTenant('esperanca')
        return await this.login('prof.silva', '123456')
      } else if (role === 'STUDENT') {
        await tenantStore.switchTenant('esperanca')
        return await this.login('l.baptista', '123456')
      }
    },

    logout() {
      this.user = null
      this.token = null
      localStorage.removeItem('edugest_token')
      localStorage.removeItem('edugest_user')
    }
  }
})
