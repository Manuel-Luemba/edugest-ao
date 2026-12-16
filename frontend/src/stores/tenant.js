import { defineStore } from 'pinia'
import apiClient from '@/api/client'

export const useTenantStore = defineStore('tenant', {
  state: () => ({
    activeTenantSlug: localStorage.getItem('edugest_active_tenant') || 'esperanca',
    currentSchool: null,
    availableTenants: [],
    loading: false,
    error: null,
  }),

  getters: {
    isModuleEnabled: (state) => (moduleKey) => {
      // If no school info yet or superadmin, default to true
      if (!state.currentSchool || !state.currentSchool.enabled_modules) return true
      const mods = state.currentSchool.enabled_modules
      if (Object.keys(mods).length === 0) return true
      return mods[moduleKey] !== false
    }
  },

  actions: {
    async fetchPublicTenants() {
      try {
        const res = await apiClient.get('/api/saas/tenants/public_directory/')
        this.availableTenants = res.data
        return res.data
      } catch (err) {
        console.error('Error fetching public tenants', err)
      }
    },

    async fetchCurrentSchoolInfo() {
      try {
        this.loading = true
        const res = await apiClient.get('/api/school/info/')
        this.currentSchool = res.data
        return res.data
      } catch (err) {
        console.error('Error fetching school info', err)
      } finally {
        this.loading = false
      }
    },

    async switchTenant(slug) {
      this.activeTenantSlug = slug
      localStorage.setItem('edugest_active_tenant', slug)
      await this.fetchCurrentSchoolInfo()
    },

    async createTenant(tenantData) {
      const res = await apiClient.post('/api/saas/tenants/', tenantData)
      await this.fetchPublicTenants()
      return res.data
    }
  }
})
