<template>
  <div class="min-h-screen bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 flex items-center justify-center p-6 selection:bg-indigo-500 selection:text-white">
    <div class="max-w-md w-full bg-white rounded-3xl shadow-2xl p-8 border border-slate-100">
      <!-- Header -->
      <div class="text-center mb-8">
        <div class="w-14 h-14 bg-gradient-to-tr from-indigo-600 to-violet-500 rounded-2xl mx-auto flex items-center justify-center text-white shadow-lg shadow-indigo-500/30 mb-4">
          <GraduationCap class="w-8 h-8" />
        </div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight">EduGest SaaS</h1>
        <p class="text-xs text-slate-500 mt-1">Sistema Integrado de Gestão Escolar Multitenant</p>
      </div>

      <!-- Quick Demo Login Bar -->
      <div class="mb-6 p-3.5 bg-indigo-50/80 rounded-2xl border border-indigo-100">
        <p class="text-xs font-bold text-indigo-900 mb-2 flex items-center gap-1.5">
          <Sparkles class="w-4 h-4 text-indigo-600" />
          Acesso Rápido de Demonstração:
        </p>
        <div class="grid grid-cols-2 gap-2 text-xs">
          <button
            @click="quickLogin('ADMIN')"
            class="px-3 py-2 bg-white text-indigo-700 font-bold rounded-xl border border-indigo-200 hover:bg-indigo-600 hover:text-white transition-all shadow-sm flex items-center justify-center gap-1.5"
          >
            🏫 Diretor Escolar
          </button>
          <button
            @click="quickLogin('TEACHER')"
            class="px-3 py-2 bg-white text-indigo-700 font-bold rounded-xl border border-indigo-200 hover:bg-indigo-600 hover:text-white transition-all shadow-sm flex items-center justify-center gap-1.5"
          >
            👨‍🏫 Professor
          </button>
          <button
            @click="quickLogin('STUDENT')"
            class="px-3 py-2 bg-white text-indigo-700 font-bold rounded-xl border border-indigo-200 hover:bg-indigo-600 hover:text-white transition-all shadow-sm flex items-center justify-center gap-1.5"
          >
            🎓 Aluno / Pai
          </button>
          <button
            @click="quickLogin('SUPERADMIN')"
            class="px-3 py-2 bg-white text-indigo-700 font-bold rounded-xl border border-indigo-200 hover:bg-indigo-600 hover:text-white transition-all shadow-sm flex items-center justify-center gap-1.5"
          >
            🌐 SaaS Superadmin
          </button>
        </div>
      </div>

      <div class="relative flex py-2 items-center mb-6">
        <div class="flex-grow border-t border-slate-200"></div>
        <span class="flex-shrink mx-4 text-[11px] font-bold text-slate-400 uppercase tracking-wider">ou credenciais</span>
        <div class="flex-grow border-t border-slate-200"></div>
      </div>

      <!-- Login Form -->
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <div v-if="authStore.error" class="p-3 bg-rose-50 border border-rose-200 rounded-xl text-rose-700 text-xs font-semibold">
          {{ authStore.error }}
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Nome de Utilizador</label>
          <input
            v-model="username"
            type="text"
            required
            placeholder="Ex: diretor ou prof.silva"
            class="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 font-medium text-slate-800"
          />
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Palavra-passe</label>
          <input
            v-model="password"
            type="password"
            required
            placeholder="••••••••"
            class="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 font-medium text-slate-800"
          />
        </div>

        <button
          type="submit"
          :disabled="authStore.loading"
          class="w-full py-3 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-bold rounded-xl shadow-lg shadow-indigo-600/30 transition-all text-sm mt-2 flex items-center justify-center gap-2"
        >
          <span v-if="authStore.loading">A entrar...</span>
          <span v-else>Entrar no Sistema</span>
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { GraduationCap, Sparkles } from 'lucide-vue-next'

const router = useRouter()
const authStore = useAuthStore()

const username = ref('diretor')
const password = ref('123456')

async function handleSubmit() {
  try {
    await authStore.login(username.value, password.value)
    router.push('/')
  } catch (err) {
    // Error is set in store
  }
}

async function quickLogin(role) {
  try {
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
  } catch (err) {
    console.error(err)
  }
}
</script>
