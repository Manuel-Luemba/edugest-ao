<template>
  <div class="space-y-6">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <UserPlus class="w-7 h-7 text-indigo-600" />
          Candidaturas & Pré-Matrículas Online
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Triagem de inscrições externas submetidas por novos encarregados de educação.
        </p>
      </div>
    </div>

    <!-- Applications Table -->
    <div class="bg-white rounded-3xl shadow-sm border border-slate-100 overflow-hidden">
      <div class="p-4 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
        <span class="text-xs font-bold text-slate-700">{{ applications.length }} Candidaturas Submetidas</span>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs">
          <thead>
            <tr class="bg-slate-50 border-b border-slate-100 text-slate-400 uppercase font-semibold">
              <th class="py-3 px-5">Código</th>
              <th class="py-3 px-5">Candidato</th>
              <th class="py-3 px-5">Classe Pretendida</th>
              <th class="py-3 px-5">Encarregado / Contacto</th>
              <th class="py-3 px-5 text-center">Estado</th>
              <th class="py-3 px-5 text-right">Ação</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 font-medium">
            <tr v-for="app in applications" :key="app.id" class="hover:bg-slate-50/60">
              <td class="py-3 px-5 font-mono font-bold text-indigo-700">{{ app.code }}</td>
              <td class="py-3 px-5 font-bold text-slate-900">{{ app.candidate_name }}</td>
              <td class="py-3 px-5 font-bold">{{ app.grade_level_name }}</td>
              <td class="py-3 px-5">
                {{ app.parent_name }}
                <span class="block text-[10px] text-slate-400 font-mono">{{ app.parent_phone }}</span>
              </td>
              <td class="py-3 px-5 text-center">
                <span
                  class="px-2.5 py-1 rounded-full text-[10px] font-extrabold uppercase"
                  :class="app.status === 'APPROVED' ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-700'"
                >
                  {{ app.status_display }}
                </span>
              </td>
              <td class="py-3 px-5 text-right flex items-center justify-end gap-2">
                <button
                  v-if="app.status === 'SUBMITTED'"
                  @click="approveApp(app.id)"
                  class="px-3 py-1 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-[11px] rounded-lg transition-colors"
                >
                  Aprovar
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import apiClient from '@/api/client'
import { UserPlus } from 'lucide-vue-next'

const applications = ref([])

onMounted(async () => {
  await loadApplications()
})

async function loadApplications() {
  try {
    const res = await apiClient.get('/api/admissions/applications/')
    applications.value = res.data
  } catch (err) {
    console.error('Error loading applications', err)
  }
}

async function approveApp(id) {
  try {
    await apiClient.post(`/api/admissions/applications/${id}/approve/`)
    await loadApplications()
  } catch (err) {
    alert('Erro ao aprovar: ' + err.message)
  }
}
</script>
