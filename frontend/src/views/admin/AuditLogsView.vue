<template>
  <div class="space-y-6">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <ShieldAlert class="w-7 h-7 text-indigo-600" />
          Rasto Central de Auditoria & Segurança
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Registo cronológico e imutável de todas as ações de professores, tesoureiros e diretores.
        </p>
      </div>

      <div class="flex items-center gap-3">
        <!-- Module Filter -->
        <select
          v-model="selectedModule"
          @change="loadLogs"
          class="px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-xs font-bold text-slate-800 shadow-sm"
        >
          <option value="">Todos os Módulos</option>
          <option value="EVALUATION">Notas & Avaliações</option>
          <option value="FINANCE">Tesouraria & Propinas</option>
          <option value="DOCUMENT">Emissão Documental</option>
          <option value="AUTH">Sessões & Logins</option>
          <option value="ACADEMIC">Gestão Académica</option>
        </select>

        <button
          @click="loadLogs"
          class="px-4 py-2 bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <RefreshCw class="w-4 h-4" :class="{ 'animate-spin': loading }" />
          Atualizar
        </button>
      </div>
    </div>

    <!-- Security KPI Cards -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <StatCard
        title="Eventos Rastreabilidade"
        :value="logs.length"
        subtitle="registos no tenant atual"
        variant="indigo"
      >
        <template #icon>
          <FileCheck class="w-6 h-6 text-indigo-600" />
        </template>
      </StatCard>

      <StatCard
        title="Isolamento de Dados"
        value="PostgreSQL Schema"
        subtitle="zero contaminação cruzada"
        variant="emerald"
      >
        <template #icon>
          <Lock class="w-6 h-6 text-emerald-600" />
        </template>
      </StatCard>

      <StatCard
        title="Validação Criptográfica"
        value="QR Code Ativo"
        subtitle="verificação pública online"
        variant="sky"
      >
        <template #icon>
          <QrCode class="w-6 h-6 text-sky-600" />
        </template>
      </StatCard>

      <StatCard
        title="Autenticação"
        value="JWT RBAC"
        subtitle="controlo de perfis estrito"
        variant="amber"
      >
        <template #icon>
          <KeyRound class="w-6 h-6 text-amber-600" />
        </template>
      </StatCard>
    </div>

    <!-- Audit Log Table Container -->
    <div class="bg-white rounded-3xl shadow-sm border border-slate-100 overflow-hidden">
      <!-- Search and Count Bar -->
      <div class="p-4 border-b border-slate-100 flex flex-wrap items-center justify-between gap-3 bg-slate-50/50">
        <div class="flex items-center gap-2 flex-1 max-w-sm">
          <Search class="w-4 h-4 text-slate-400" />
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Pesquisar por operador, IP ou evento..."
            class="w-full bg-transparent border-none text-xs font-medium text-slate-800 focus:outline-none"
          />
        </div>

        <span class="text-xs font-bold text-slate-500">
          {{ filteredLogs.length }} Eventos Registados
        </span>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs">
          <thead>
            <tr class="bg-slate-50/80 border-b border-slate-100 text-slate-400 uppercase font-semibold">
              <th class="py-3 px-5">Data & Hora</th>
              <th class="py-3 px-5">Operador / Cargo</th>
              <th class="py-3 px-5">Ação & Módulo</th>
              <th class="py-3 px-5">Descrição do Evento</th>
              <th class="py-3 px-5">Entidade Alvo</th>
              <th class="py-3 px-5 text-right">Origem (IP)</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-slate-700 font-medium">
            <tr v-for="log in filteredLogs" :key="log.id" class="hover:bg-slate-50/60 transition-colors">
              <td class="py-3.5 px-5 font-mono text-[11px] text-slate-500 whitespace-nowrap">
                {{ formatDate(log.timestamp) }}
              </td>
              <td class="py-3.5 px-5 font-bold text-slate-900">
                {{ log.actor_name }}
                <span class="block text-[10px] text-indigo-600 font-medium">{{ log.actor_role }}</span>
              </td>
              <td class="py-3.5 px-5">
                <span
                  class="px-2 py-0.5 rounded-full text-[9px] font-extrabold uppercase mr-1.5"
                  :class="actionBadgeClass(log.action)"
                >
                  {{ log.action_display || log.action }}
                </span>
                <span class="text-[10px] text-slate-500 font-bold">
                  {{ log.module_display || log.module }}
                </span>
              </td>
              <td class="py-3.5 px-5 max-w-md">
                <p class="text-slate-800 leading-relaxed">{{ log.description }}</p>
              </td>
              <td class="py-3.5 px-5">
                <span v-if="log.target_entity" class="bg-slate-100 text-slate-700 px-2 py-0.5 rounded text-[10px] font-mono">
                  {{ log.target_entity }}
                </span>
                <span v-else class="text-slate-400">-</span>
              </td>
              <td class="py-3.5 px-5 text-right font-mono text-[11px] text-slate-500">
                {{ log.ip_address || '127.0.0.1' }}
              </td>
            </tr>
            <tr v-if="filteredLogs.length === 0">
              <td colspan="6" class="py-8 text-center text-slate-400">
                Nenhum registo de auditoria localizado para os filtros selecionados.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import apiClient from '@/api/client'
import StatCard from '@/components/common/StatCard.vue'
import {
  ShieldAlert,
  FileCheck,
  Lock,
  QrCode,
  KeyRound,
  RefreshCw,
  Search
} from 'lucide-vue-next'

const logs = ref([])
const loading = ref(false)
const selectedModule = ref('')
const searchQuery = ref('')

const filteredLogs = computed(() => {
  if (!searchQuery.value) return logs.value
  const q = searchQuery.value.toLowerCase()
  return logs.value.filter(l => 
    l.actor_name?.toLowerCase().includes(q) ||
    l.description?.toLowerCase().includes(q) ||
    l.ip_address?.toLowerCase().includes(q) ||
    l.target_entity?.toLowerCase().includes(q)
  )
})

onMounted(async () => {
  await loadLogs()
})

async function loadLogs() {
  loading.value = true
  try {
    const params = {}
    if (selectedModule.value) params.module = selectedModule.value
    const res = await apiClient.get('/api/audit/logs/', { params })
    logs.value = res.data
  } catch (err) {
    console.error('Error loading audit logs', err)
  } finally {
    loading.value = false
  }
}

function formatDate(isoStr) {
  if (!isoStr) return '-'
  const d = new Date(isoStr)
  return d.toLocaleString('pt-AO', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

function actionBadgeClass(act) {
  switch (act) {
    case 'CREATE': return 'bg-emerald-50 text-emerald-700 border border-emerald-200'
    case 'UPDATE': return 'bg-indigo-50 text-indigo-700 border border-indigo-200'
    case 'DELETE': return 'bg-rose-50 text-rose-700 border border-rose-200'
    case 'PRINT': return 'bg-amber-50 text-amber-700 border border-amber-200'
    case 'LOGIN': return 'bg-sky-50 text-sky-700 border border-sky-200'
    default: return 'bg-slate-100 text-slate-700'
  }
}
</script>
