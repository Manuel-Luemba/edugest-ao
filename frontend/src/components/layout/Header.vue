<template>
  <header class="h-16 bg-white border-b border-slate-200/80 px-6 flex items-center justify-between sticky top-0 z-30">
    <!-- Left: Current Tenant / School Info -->
    <div class="flex items-center gap-3">
      <div class="flex items-center gap-2.5 px-3 py-1.5 bg-indigo-50/80 rounded-xl border border-indigo-100/80">
        <div class="w-7 h-7 rounded-lg bg-indigo-600 text-white font-bold flex items-center justify-center text-xs shadow-sm">
          {{ schoolInitials }}
        </div>
        <div>
          <h2 class="text-xs font-bold text-slate-800 leading-tight">
            {{ tenantStore.currentSchool?.name || 'EduGest Multitenant' }}
          </h2>
          <span class="text-[10px] text-indigo-600 font-semibold uppercase tracking-wider">
            Schema: {{ tenantStore.activeTenantSlug }}
          </span>
        </div>
      </div>

      <!-- Quick Switcher for Demo Tenants -->
      <select
        :value="tenantStore.activeTenantSlug"
        @change="handleTenantChange($event.target.value)"
        class="text-xs border border-slate-200 rounded-lg px-2.5 py-1.5 bg-slate-50 text-slate-700 hover:border-indigo-400 focus:outline-none focus:ring-1 focus:ring-indigo-500 font-medium cursor-pointer"
        title="Alternar Escola (Multi-tenant)"
      >
        <option value="public">🌐 SaaS Admin (Public)</option>
        <option value="esperanca">🏫 Colégio Esperança (Demo)</option>
        <option v-for="t in tenantStore.availableTenants.filter(x => x.slug !== 'esperanca' && x.slug !== 'public')" :key="t.id" :value="t.slug">
          🏫 {{ t.name }}
        </option>
      </select>
    </div>

    <!-- Right: Quick Demo Persona Switcher & User Profile -->
    <div class="flex items-center gap-4">
      <!-- Fast Demo Role Switch Buttons -->
      <div class="hidden md:flex items-center bg-slate-100 p-1 rounded-xl gap-1 text-xs font-semibold">
        <span class="text-[10px] text-slate-400 px-2 uppercase tracking-wider">Demo:</span>
        <button
          @click="switchRole('ADMIN')"
          :class="authStore.user?.role === 'ADMIN' ? 'bg-white text-indigo-700 shadow-sm' : 'text-slate-600 hover:text-slate-900'"
          class="px-2.5 py-1 rounded-lg transition-all"
        >
          Diretor
        </button>
        <button
          @click="switchRole('TEACHER')"
          :class="authStore.user?.role === 'TEACHER' ? 'bg-white text-indigo-700 shadow-sm' : 'text-slate-600 hover:text-slate-900'"
          class="px-2.5 py-1 rounded-lg transition-all"
        >
          Professor
        </button>
        <button
          @click="switchRole('STUDENT')"
          :class="authStore.user?.role === 'STUDENT' ? 'bg-white text-indigo-700 shadow-sm' : 'text-slate-600 hover:text-slate-900'"
          class="px-2.5 py-1 rounded-lg transition-all"
        >
          Aluno
        </button>
        <button
          @click="switchRole('SUPERADMIN')"
          :class="authStore.user?.role === 'SUPERADMIN' ? 'bg-white text-indigo-700 shadow-sm' : 'text-slate-600 hover:text-slate-900'"
          class="px-2.5 py-1 rounded-lg transition-all"
        >
          SaaS Admin
        </button>
      </div>

      <!-- User avatar & logout -->
      <div class="flex items-center gap-3 pl-2 border-l border-slate-200">
        <div class="text-right hidden sm:block">
          <p class="text-xs font-bold text-slate-800 leading-tight">{{ authStore.user?.full_name || 'Utilizador' }}</p>
          <p class="text-[11px] font-medium text-slate-500">{{ roleDisplay }}</p>
        </div>
        <div class="w-9 h-9 rounded-full bg-slate-200 border-2 border-white shadow-sm flex items-center justify-center font-bold text-slate-700 text-xs">
          {{ userInitials }}
        </div>
        <button
          @click="handleLogout"
          class="text-xs text-rose-600 hover:text-rose-700 hover:bg-rose-50 px-2.5 py-1.5 rounded-lg font-medium transition-colors"
          title="Terminar Sessão"
        >
          Sair
        </button>
      </div>
    </div>
  </header>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useTenantStore } from '@/stores/tenant'

const router = useRouter()
const authStore = useAuthStore()
const tenantStore = useTenantStore()

onMounted(async () => {
  await tenantStore.fetchPublicTenants()
  if (authStore.isAuthenticated) {
    await tenantStore.fetchCurrentSchoolInfo()
  }
})

const schoolInitials = computed(() => {
  const name = tenantStore.currentSchool?.name || 'EG'
  return name.split(' ').map(n => n[0]).slice(0, 2).join('').toUpperCase()
})

const userInitials = computed(() => {
  const name = authStore.user?.full_name || 'US'
  return name.split(' ').map(n => n[0]).slice(0, 2).join('').toUpperCase()
})

const roleDisplay = computed(() => {
  const roles = {
    SUPERADMIN: 'Super Administrador SaaS',
    ADMIN: 'Direção Escolar',
    SECRETARY: 'Secretaria',
    TEACHER: 'Professor',
    STUDENT: 'Aluno',
    PARENT: 'Encarregado',
  }
  return roles[authStore.user?.role] || authStore.user?.role || 'Visitante'
})

async function handleTenantChange(slug) {
  await tenantStore.switchTenant(slug)
  if (slug === 'public') {
    await authStore.quickDemoLogin('SUPERADMIN')
    router.push('/saas')
  } else {
    await authStore.quickDemoLogin('ADMIN')
    router.push('/')
  }
}

async function switchRole(role) {
  await authStore.quickDemoLogin(role)
  if (role === 'SUPERADMIN') {
    router.push('/saas')
  } else if (role === 'STUDENT') {
    router.push('/boletim')
  } else if (role === 'TEACHER') {
    router.push('/notas')
  } else {
    router.push('/')
  }
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>
