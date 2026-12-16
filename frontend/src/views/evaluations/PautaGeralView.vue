<template>
  <div class="space-y-6 max-w-7xl mx-auto">
    <!-- Action Toolbar (Hidden in Print) -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 print:hidden bg-white p-5 rounded-2xl shadow-sm border border-slate-100">
      <div>
        <h1 class="text-xl font-black text-slate-800 tracking-tight flex items-center gap-2">
          <Table2 class="w-6 h-6 text-indigo-600" />
          Pauta Geral da Turma • Conselho de Avaliação
        </h1>
        <p class="text-xs text-slate-500 mt-0.5">
          Tabulão oficial de aproveitamento escolar com todas as disciplinas e decisão do Conselho de Turma (MED Angola).
        </p>
      </div>

      <div class="flex flex-wrap items-center gap-3">
        <!-- Classroom Selector -->
        <div>
          <select
            v-model="selectedClassroomId"
            @change="loadPautaGeral"
            class="px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold text-slate-800"
          >
            <option v-for="c in classrooms" :key="c.id" :value="c.id">
              {{ c.name }} ({{ c.grade_level_name }})
            </option>
          </select>
        </div>

        <!-- Period Selector -->
        <div>
          <select
            v-model="selectedTermId"
            @change="loadPautaGeral"
            class="px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold text-slate-800"
          >
            <option :value="null">Ano Letivo Completo (CAP Final)</option>
            <option v-for="t in terms" :key="t.id" :value="t.id">
              {{ t.name }}
            </option>
          </select>
        </div>

        <button
          @click="window.print()"
          class="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <Printer class="w-4 h-4" />
          Imprimir Pauta Geral (A3/A4)
        </button>
      </div>
    </div>

    <!-- Official Printable Pauta Geral Document -->
    <div class="bg-white rounded-3xl p-8 sm:p-10 shadow-sm border border-slate-200 print:shadow-none print:border-none print:p-0 overflow-x-auto text-slate-900">
      <!-- Letterhead -->
      <div class="text-center pb-6 border-b-2 border-slate-900 space-y-1">
        <h2 class="text-xs font-bold uppercase tracking-widest text-slate-700">
          República de Angola • Ministério da Educação
        </h2>
        <h3 class="text-sm font-black uppercase text-slate-800">
          {{ tenantStore.currentSchool?.name || 'Colégio Esperança Internacional' }}
        </h3>
        <h1 class="text-lg sm:text-xl font-black uppercase tracking-tight text-slate-900 pt-1 underline underline-offset-4 decoration-2">
          Pauta Geral de Aproveitamento • {{ selectedTermId ? 'Avaliação Trimestral' : 'Classificação Anual Final' }}
        </h1>
        <div class="flex items-center justify-center gap-6 text-xs font-bold text-slate-600 pt-2 font-mono">
          <span>Classe: {{ pautaData.grade_level || '10ª Classe' }}</span>
          <span>•</span>
          <span>Turma: {{ pautaData.classroom_name || 'Turma A' }}</span>
          <span>•</span>
          <span>Ano Letivo: {{ pautaData.academic_year || '2026/2027' }}</span>
          <span>•</span>
          <span>Diretor de Turma: {{ pautaData.head_teacher_name }}</span>
        </div>
      </div>

      <!-- Master Matrix Table -->
      <div class="mt-6">
        <table class="w-full text-left text-[11px] border-collapse border border-slate-900">
          <thead>
            <tr class="bg-slate-900 text-white uppercase font-bold text-[10px]">
              <th class="py-2.5 px-3 border border-slate-700 w-12 text-center">Nº</th>
              <th class="py-2.5 px-3 border border-slate-700 w-24">Nº Proc.</th>
              <th class="py-2.5 px-3 border border-slate-700 min-w-[200px]">Nome Completo do Aluno</th>
              <!-- Subject Columns -->
              <th
                v-for="sub in pautaData.subjects"
                :key="sub.id"
                class="py-2.5 px-2 border border-slate-700 text-center w-20"
                :title="sub.name"
              >
                {{ sub.code || sub.name.substring(0, 4).toUpperCase() }}
              </th>
              <!-- Summary Columns -->
              <th class="py-2.5 px-2 border border-slate-700 text-center w-20 bg-indigo-950">Média Geral</th>
              <th class="py-2.5 px-2 border border-slate-700 text-center w-20">Deficiências</th>
              <th class="py-2.5 px-3 border border-slate-700 text-center w-32 bg-slate-800">Decisão Final</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-300 font-medium">
            <tr
              v-for="(st, idx) in pautaData.students"
              :key="st.enrollment_id"
              class="hover:bg-slate-50 transition-colors"
            >
              <td class="py-2 px-3 border border-slate-300 text-center font-bold text-slate-500 font-mono">
                {{ idx + 1 }}
              </td>
              <td class="py-2 px-3 border border-slate-300 font-mono font-bold text-slate-700">
                {{ st.student_number }}
              </td>
              <td class="py-2 px-3 border border-slate-300 font-bold text-slate-900">
                {{ st.full_name }}
              </td>

              <!-- Subject Scores -->
              <td
                v-for="sub in pautaData.subjects"
                :key="sub.id"
                class="py-2 px-2 border border-slate-300 text-center font-mono font-bold"
              >
                <span
                  v-if="st.subjects[sub.id]?.score !== null && st.subjects[sub.id]?.score !== undefined"
                  :class="st.subjects[sub.id].score >= 9.5 ? 'text-slate-900' : 'text-rose-600 font-black'"
                >
                  {{ st.subjects[sub.id].score }}
                </span>
                <span v-else class="text-slate-300">-</span>
              </td>

              <!-- GPA -->
              <td class="py-2 px-2 border border-slate-300 text-center font-mono font-black bg-slate-50">
                <span v-if="st.gpa !== null" :class="st.gpa >= 9.5 ? 'text-indigo-900' : 'text-rose-600'">
                  {{ st.gpa }}
                </span>
                <span v-else class="text-slate-300">-</span>
              </td>

              <!-- Deficiencies -->
              <td class="py-2 px-2 border border-slate-300 text-center font-bold">
                <span :class="st.deficiency_count > 0 ? 'text-rose-600 font-black' : 'text-emerald-700'">
                  {{ st.deficiency_count }}
                </span>
              </td>

              <!-- Decision Badge -->
              <td class="py-2 px-3 border border-slate-300 text-center">
                <span
                  class="px-2 py-0.5 rounded text-[10px] font-black uppercase tracking-wider inline-block"
                  :class="decisionBadgeClass(st.decision)"
                >
                  {{ st.decision }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Regulatory Signatures Block of Class Council -->
      <div class="mt-16 pt-8 border-t-2 border-slate-900 grid grid-cols-2 sm:grid-cols-4 gap-6 text-center text-[11px] font-sans">
        <div>
          <div class="border-b border-slate-900 pb-1 mb-2"></div>
          <p class="font-black uppercase text-slate-900">O Diretor de Turma</p>
          <p class="text-slate-500 text-[10px]">{{ pautaData.head_teacher_name }}</p>
        </div>
        <div>
          <div class="border-b border-slate-900 pb-1 mb-2"></div>
          <p class="font-black uppercase text-slate-900">Representante Docente</p>
          <p class="text-slate-500 text-[10px]">Corpo Docente</p>
        </div>
        <div>
          <div class="border-b border-slate-900 pb-1 mb-2"></div>
          <p class="font-black uppercase text-slate-900">Secretaria Pedagógica</p>
          <p class="text-slate-500 text-[10px]">Sec. Geral</p>
        </div>
        <div>
          <div class="border-b border-slate-900 pb-1 mb-2"></div>
          <p class="font-black uppercase text-slate-900">O Diretor Geral</p>
          <p class="text-slate-500 text-[10px]">Visto & Homologado</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useTenantStore } from '@/stores/tenant'
import apiClient from '@/api/client'
import { Table2, Printer } from 'lucide-vue-next'

const route = useRoute()
const tenantStore = useTenantStore()

const classrooms = ref([])
const terms = ref([])
const selectedClassroomId = ref(null)
const selectedTermId = ref(null)

const pautaData = ref({
  classroom_id: null,
  classroom_name: '',
  grade_level: '',
  academic_year: '',
  head_teacher_name: '',
  subjects: [],
  students: []
})

onMounted(async () => {
  try {
    const [resClasses, resTerms] = await Promise.all([
      apiClient.get('/api/academic/classrooms/'),
      apiClient.get('/api/academic/terms/')
    ])
    classrooms.value = resClasses.data
    terms.value = resTerms.data

    const qClass = route.query.classroom
    if (qClass && classrooms.value.some(c => c.id === Number(qClass))) {
      selectedClassroomId.value = Number(qClass)
    } else if (classrooms.value.length > 0) {
      selectedClassroomId.value = classrooms.value[0].id
    }

    await loadPautaGeral()
  } catch (err) {
    console.error('Error loading pauta geral metadata', err)
  }
})

async function loadPautaGeral() {
  if (!selectedClassroomId.value) return
  try {
    const params = { classroom: selectedClassroomId.value }
    if (selectedTermId.value) {
      params.term = selectedTermId.value
    }
    const res = await apiClient.get('/api/evaluations/grades/pauta_geral/', { params })
    pautaData.value = res.data
  } catch (err) {
    console.error('Error loading pauta geral', err)
  }
}

function decisionBadgeClass(decision) {
  if (decision === 'APROVADO') return 'bg-emerald-50 text-emerald-800 border border-emerald-300'
  if (decision === 'RECURSO') return 'bg-amber-50 text-amber-800 border border-amber-300'
  if (decision === 'RETIDO') return 'bg-rose-50 text-rose-800 border border-rose-300'
  return 'bg-slate-100 text-slate-600'
}
</script>
