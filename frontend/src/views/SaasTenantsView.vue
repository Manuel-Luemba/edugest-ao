<template>
  <div class="space-y-6">
    <!-- Top Bar -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <Building2 class="w-7 h-7 text-indigo-600" />
          Gestão de Escolas & Multi-tenancy
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Painel do Super Administrador SaaS: criação, provisionamento de schemas PostgreSQL e planos de assinatura.
        </p>
      </div>

      <button
        @click="showCreateModal = true"
        class="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md shadow-indigo-600/20 transition-all flex items-center justify-center gap-2 self-start"
      >
        <Plus class="w-4 h-4" />
        Provisionar Nova Escola
      </button>
    </div>

    <!-- Info Box: Architecture Explanation -->
    <div class="bg-indigo-50/70 border border-indigo-100 rounded-2xl p-4 flex items-start gap-3">
      <div class="p-2 bg-indigo-600 text-white rounded-xl shrink-0 mt-0.5">
        <Database class="w-4 h-4" />
      </div>
      <div class="text-xs text-indigo-950">
        <p class="font-bold">Arquitetura de Isolamento Total por Schema (PostgreSQL + django-tenants)</p>
        <p class="mt-0.5 text-indigo-800 leading-relaxed">
          Cada escola provisionada abaixo possui seu próprio <strong>schema isolado</strong> no PostgreSQL. Alunos, professores, turmas, notas e faturas são mantidos estritamente confidenciais e separados fisicamente a nível de banco de dados.
        </p>
      </div>
    </div>

    <!-- Tenants Table -->
    <div class="bg-white rounded-3xl shadow-sm border border-slate-100 overflow-hidden">
      <div class="p-5 border-b border-slate-100 flex items-center justify-between">
        <h2 class="text-sm font-extrabold text-slate-800">Escolas Registadas na Plataforma</h2>
        <span class="text-xs font-bold px-2.5 py-1 bg-slate-100 text-slate-600 rounded-lg">
          {{ tenants.length }} Escolas Ativas
        </span>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs">
          <thead>
            <tr class="bg-slate-50/80 border-b border-slate-100 text-slate-400 uppercase font-semibold">
              <th class="py-3 px-5">Instituição / Escola</th>
              <th class="py-3 px-5">Schema PostgreSQL</th>
              <th class="py-3 px-5">Subdomínio / Slug</th>
              <th class="py-3 px-5">Regime Letivo</th>
              <th class="py-3 px-5">Plano</th>
              <th class="py-3 px-5">Moeda</th>
              <th class="py-3 px-5 text-right">Ação</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-slate-700 font-medium">
            <tr v-for="t in tenants" :key="t.id" class="hover:bg-slate-50/60 transition-colors">
              <td class="py-4 px-5 font-bold text-slate-800 flex items-center gap-3">
                <div class="w-9 h-9 rounded-xl bg-indigo-50 border border-indigo-100 text-indigo-600 font-extrabold flex items-center justify-center text-xs">
                  {{ t.name[0] }}
                </div>
                <div>
                  <p class="font-bold text-slate-800">{{ t.name }}</p>
                  <p class="text-[10px] text-slate-400">{{ t.email || 'Sem email' }}</p>
                </div>
              </td>
              <td class="py-4 px-5">
                <span class="px-2.5 py-1 rounded-lg bg-slate-100 text-slate-800 font-mono text-[11px] font-bold">
                  {{ t.schema_name }}
                </span>
              </td>
              <td class="py-4 px-5">
                <span class="text-indigo-600 font-semibold">{{ t.slug }}.localhost</span>
              </td>
              <td class="py-4 px-5">
                <span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-indigo-50 text-indigo-700 border border-indigo-200">
                  {{ t.academic_system }}
                </span>
              </td>
              <td class="py-4 px-5">
                <span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                  {{ t.plan }}
                </span>
              </td>
              <td class="py-4 px-5 font-bold text-slate-800">{{ t.currency }}</td>
              <td class="py-4 px-5 text-right">
                <button
                  @click="enterSchool(t.slug)"
                  class="px-3 py-1.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-[11px] rounded-lg transition-all shadow-sm"
                >
                  Aceder à Escola &rarr;
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal: Criar Nova Escola -->
    <Modal v-model="showCreateModal" title="Provisionar Nova Instituição Escolar">
      <form @submit.prevent="handleCreateTenant" class="space-y-4">
        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Nome da Escola</label>
          <input
            v-model="newTenant.name"
            type="text"
            required
            placeholder="Ex: Instituto Médio Politécnico da Paz"
            class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
          />
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Subdomínio / Slug</label>
            <input
              v-model="newTenant.slug"
              type="text"
              required
              placeholder="Ex: ip-paz"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-mono font-medium"
            />
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Moeda Principal</label>
            <select
              v-model="newTenant.currency"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            >
              <option value="AOA">AOA - Kwanza (Angola)</option>
              <option value="BRL">BRL - Real (Brasil)</option>
              <option value="EUR">EUR - Euro (Portugal)</option>
              <option value="USD">USD - Dólar Americano</option>
            </select>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Regime Letivo</label>
            <select
              v-model="newTenant.academic_system"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            >
              <option value="TRIMESTRAL">Trimestral (1º, 2º e 3º Trimestre)</option>
              <option value="BIMESTRAL">Bimestral (1º ao 4º Bimestre)</option>
              <option value="SEMESTRAL">Semestral (1º e 2º Semestre)</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Plano de Subscrição</label>
            <select
              v-model="newTenant.plan"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            >
              <option value="TRIAL">Experimental (14 dias)</option>
              <option value="BASIC">Básico (Até 200 alunos)</option>
              <option value="PRO">Profissional (Até 1.000 alunos)</option>
              <option value="ENTERPRISE">Enterprise (Ilimitado)</option>
            </select>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Email de Contato</label>
            <input
              v-model="newTenant.email"
              type="email"
              placeholder="direcao@escola.edu"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            />
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Telefone</label>
            <input
              v-model="newTenant.phone"
              type="text"
              placeholder="+244 923 000 000"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            />
          </div>
        </div>

        <div class="pt-4 flex items-center justify-end gap-3 border-t border-slate-100">
          <button
            type="button"
            @click="showCreateModal = false"
            class="px-4 py-2 border border-slate-200 text-slate-600 font-bold text-xs rounded-xl hover:bg-slate-50 transition-colors"
          >
            Cancelar
          </button>
          <button
            type="submit"
            :disabled="creating"
            class="px-5 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
          >
            <span v-if="creating">Criando Schema...</span>
            <span v-else>Criar e Provisionar</span>
          </button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useTenantStore } from '@/stores/tenant'
import { useAuthStore } from '@/stores/auth'
import apiClient from '@/api/client'
import Modal from '@/components/common/Modal.vue'
import { Building2, Plus, Database } from 'lucide-vue-next'

const router = useRouter()
const tenantStore = useTenantStore()
const authStore = useAuthStore()

const tenants = ref([])
const showCreateModal = ref(false)
const creating = ref(false)

const newTenant = ref({
  name: '',
  slug: '',
  currency: 'AOA',
  academic_system: 'TRIMESTRAL',
  plan: 'PRO',
  email: '',
  phone: '',
})

onMounted(async () => {
  await loadTenants()
})

async function loadTenants() {
  try {
    const res = await apiClient.get('/api/saas/tenants/')
    // Exclude public from the list of schools
    tenants.value = res.data.filter(t => t.schema_name !== 'public')
  } catch (err) {
    console.error('Error fetching tenants', err)
  }
}

async function handleCreateTenant() {
  creating.value = true
  try {
    await apiClient.post('/api/saas/tenants/', newTenant.value)
    showCreateModal.value = false
    newTenant.value = {
      name: '',
      slug: '',
      currency: 'AOA',
      academic_system: 'TRIMESTRAL',
      plan: 'PRO',
      email: '',
      phone: '',
    }
    await loadTenants()
    await tenantStore.fetchPublicTenants()
  } catch (err) {
    alert('Erro ao provisionar escola: ' + (err.response?.data?.slug?.[0] || err.message))
  } finally {
    creating.value = false
  }
}

async function enterSchool(slug) {
  await tenantStore.switchTenant(slug)
  await authStore.quickDemoLogin('ADMIN')
  router.push('/')
}
</script>
