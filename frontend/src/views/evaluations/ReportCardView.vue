<template>
  <div class="space-y-6 max-w-5xl mx-auto">
    <!-- Top Action Bar -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 print:hidden">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <FileText class="w-7 h-7 text-indigo-600" />
          Boletim Escolar Oficial
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Emissão oficial de notas, médias anuais e termo de transição de classe.
        </p>
      </div>

      <div class="flex items-center gap-3">
        <!-- Student Selector if user is staff -->
        <select
          v-if="!authStore.isStudent"
          v-model="selectedEnrollmentId"
          @change="loadReportCard"
          class="px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-xs font-bold text-slate-800 shadow-sm"
        >
          <option v-for="enr in enrollments" :key="enr.id" :value="enr.id">
            {{ enr.student_details?.full_name }} ({{ enr.classroom_name }})
          </option>
        </select>

        <button
          @click="window.print()"
          class="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <Printer class="w-4 h-4" />
          Imprimir Boletim
        </button>
      </div>
    </div>

    <!-- Printable Official Report Card Document -->
    <div class="bg-white rounded-3xl p-8 sm:p-12 shadow-sm border border-slate-200 print:shadow-none print:border-none print:p-0">
      <!-- School Official Letterhead -->
      <div class="text-center pb-6 border-b-2 border-slate-900">
        <div class="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-indigo-900 text-white font-black text-xl mb-3 shadow-sm">
          {{ schoolInitials }}
        </div>
        <h2 class="text-xl sm:text-2xl font-black text-slate-900 tracking-tight uppercase">
          {{ tenantStore.currentSchool?.name || 'Colégio Esperança Internacional' }}
        </h2>
        <p class="text-xs font-semibold text-slate-600 mt-0.5">
          Ministério da Educação • Direção Pedagógica
        </p>
        <p class="text-[11px] text-slate-400 mt-0.5">
          {{ tenantStore.currentSchool?.address || 'Luanda, Angola' }} • Tel: {{ tenantStore.currentSchool?.phone || '+244 923 000 111' }}
        </p>
        <div class="mt-4 inline-block px-4 py-1 rounded-full bg-slate-100 text-slate-800 text-xs font-extrabold uppercase tracking-wider">
          Boletim de Aproveitamento Escolar • Ano Letivo {{ reportData.academic_year || '2026/2027' }}
        </div>
      </div>

      <!-- Student Credentials Banner -->
      <div class="mt-6 p-4 rounded-2xl bg-slate-50 border border-slate-200 grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
        <div>
          <span class="text-[10px] uppercase font-bold text-slate-400">Nome do Aluno:</span>
          <p class="font-extrabold text-slate-900 text-sm mt-0.5">{{ reportData.student_name || 'Lucas Gabriel Baptista' }}</p>
        </div>
        <div>
          <span class="text-[10px] uppercase font-bold text-slate-400">Nº de Processo:</span>
          <p class="font-mono font-extrabold text-indigo-700 text-sm mt-0.5">{{ reportData.student_number || '2026001' }}</p>
        </div>
        <div>
          <span class="text-[10px] uppercase font-bold text-slate-400">Turma:</span>
          <p class="font-extrabold text-slate-800 text-sm mt-0.5">{{ reportData.classroom_name || '10ª Classe - Turma A' }}</p>
        </div>
        <div>
          <span class="text-[10px] uppercase font-bold text-slate-400">Regime:</span>
          <p class="font-extrabold text-slate-800 text-sm mt-0.5">{{ tenantStore.currentSchool?.academic_system || 'Trimestral' }}</p>
        </div>
      </div>

      <!-- Grades Matrix Table -->
      <div class="mt-8 overflow-x-auto">
        <table class="w-full text-left text-xs border-collapse">
          <thead>
            <tr class="bg-slate-900 text-white font-bold uppercase text-[11px]">
              <th class="py-3 px-4 border border-slate-800">Disciplina</th>
              <th v-for="t in reportData.terms" :key="t.id" class="py-3 px-4 text-center border border-slate-800 w-24">
                {{ t.name }}
              </th>
              <th class="py-3 px-4 text-center border border-slate-800 w-24 bg-indigo-950">Média (CAP)</th>
              <th class="py-3 px-4 text-center border border-slate-800 w-28">Apreciação (MED)</th>
              <th class="py-3 px-4 text-center border border-slate-800 w-28">Resultado</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-200 text-slate-800 font-medium">
            <tr v-for="s in reportData.subjects" :key="s.subject_id" class="hover:bg-slate-50 transition-colors">
              <td class="py-3 px-4 font-bold border border-slate-200">
                {{ s.subject_name }}
              </td>
              <td v-for="t in s.terms" :key="t.term_id" class="py-3 px-4 text-center border border-slate-200 font-mono font-bold">
                <span v-if="t.average !== null" :class="t.average >= 9.5 ? 'text-slate-800' : 'text-rose-600 font-extrabold'">
                  {{ t.average }}
                </span>
                <span v-else class="text-slate-300">-</span>
              </td>
              <!-- Annual Average (CAP) -->
              <td class="py-3 px-4 text-center border border-slate-200 font-mono font-extrabold bg-slate-50">
                <span v-if="s.annual_average !== null" :class="s.annual_average >= 9.5 ? 'text-indigo-900' : 'text-rose-600 font-black'">
                  {{ s.annual_average }}
                </span>
                <span v-else class="text-slate-300">-</span>
              </td>
              <!-- Qualitative Appreciation (MED) -->
              <td class="py-3 px-4 text-center border border-slate-200">
                <span
                  class="font-bold text-[11px]"
                  :class="s.annual_average >= 9.5 ? 'text-slate-800' : 'text-rose-600'"
                >
                  {{ s.qualitative || 'Em Curso' }}
                </span>
              </td>
              <!-- Subject Status -->
              <td class="py-3 px-4 text-center border border-slate-200 font-bold">
                <span
                  class="px-2.5 py-0.5 rounded text-[10px] font-black uppercase"
                  :class="s.status === 'APROVADO' ? 'text-emerald-700 bg-emerald-50 border border-emerald-200' : (s.status === 'DEFICIÊNCIA' || s.status === 'NÃO APROVADO' ? 'text-rose-700 bg-rose-50 border border-rose-200' : 'text-slate-600 bg-slate-100')"
                >
                  {{ s.status }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Final Evaluation Summary Banner -->
      <div class="mt-8 p-6 rounded-2xl bg-slate-900 text-white flex flex-col md:flex-row items-center justify-between gap-6">
        <div class="space-y-1">
          <span class="text-[11px] font-bold text-slate-400 uppercase tracking-wider">Aproveitamento Global • Normas MED Angola</span>
          <h3 class="text-xl font-black text-white">
            Média Geral (CFD): <span class="text-emerald-400">{{ reportData.final_gpa || '15.2' }} / 20 Valores</span>
            <span class="text-xs font-semibold text-slate-300 ml-2">({{ reportData.qualitative_gpa || 'Bom' }})</span>
          </h3>
          <p class="text-xs text-slate-400">
            Total de Disciplinas em Deficiência: <strong :class="reportData.deficiency_count > 0 ? 'text-rose-400' : 'text-emerald-400'">{{ reportData.deficiency_count }}</strong>
          </p>
        </div>
        <div class="flex items-center gap-3">
          <span class="text-xs text-slate-300 font-bold uppercase">Decisão do Conselho:</span>
          <span
            class="px-4 py-2 rounded-xl text-white font-black text-xs uppercase shadow-md tracking-wide"
            :class="reportData.overall_status.includes('APROVADO') ? 'bg-emerald-600 shadow-emerald-600/30' : (reportData.overall_status.includes('RECURSO') ? 'bg-amber-600 shadow-amber-600/30' : 'bg-rose-600 shadow-rose-600/30')"
          >
            {{ reportData.overall_status || 'APROVADO / TRANSITA' }}
          </span>
        </div>
      </div>


      <!-- Official Signatures Block -->
      <div class="mt-16 pt-8 border-t border-slate-200 grid grid-cols-2 gap-12 text-center text-xs">
        <div>
          <div class="w-48 mx-auto border-b border-slate-400 pb-1 mb-2"></div>
          <p class="font-extrabold text-slate-900">O Diretor de Turma</p>
          <p class="text-slate-500 text-[11px]">Prof. António Silva</p>
        </div>
        <div>
          <div class="w-48 mx-auto border-b border-slate-400 pb-1 mb-2"></div>
          <p class="font-extrabold text-slate-900">A Direção Pedagógica</p>
          <p class="text-slate-500 text-[11px]">Manuel Diretor (Carimbo Oficial)</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useTenantStore } from '@/stores/tenant'
import apiClient from '@/api/client'
import { FileText, Printer } from 'lucide-vue-next'

const authStore = useAuthStore()
const tenantStore = useTenantStore()

const enrollments = ref([])
const selectedEnrollmentId = ref(null)
const reportData = ref({
  student_name: '',
  student_number: '',
  classroom_name: '',
  academic_year: '',
  terms: [],
  subjects: [],
  final_gpa: null,
  overall_status: ''
})

const schoolInitials = computed(() => {
  const name = tenantStore.currentSchool?.name || 'EG'
  return name.split(' ').map(n => n[0]).slice(0, 2).join('').toUpperCase()
})

onMounted(async () => {
  try {
    const res = await apiClient.get('/api/academic/enrollments/')
    enrollments.value = res.data
    if (res.data.length > 0) {
      selectedEnrollmentId.value = res.data[0].id
      await loadReportCard()
    }
  } catch (err) {
    console.error('Error loading enrollments', err)
  }
})

async function loadReportCard() {
  if (!selectedEnrollmentId.value) return
  try {
    const res = await apiClient.get('/api/evaluations/grades/report_card/', {
      params: { enrollment: selectedEnrollmentId.value }
    })
    reportData.value = res.data
  } catch (err) {
    console.error('Error loading report card', err)
  }
}
</script>
