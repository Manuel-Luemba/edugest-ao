<template>
  <div class="space-y-6">
    <!-- Top Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <Award class="w-7 h-7 text-indigo-600" />
          Lançamento de Notas & Minipautas
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Grelha de avaliação contínua (MAC), provas do professor e exames trimestrais com cálculo automático de médias.
        </p>
      </div>

      <button
        @click="saveBulkGrades"
        :disabled="saving || !selectedClassroomSubject"
        class="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-bold text-xs rounded-xl shadow-md shadow-indigo-600/20 transition-all flex items-center justify-center gap-2 self-start"
      >
        <Save class="w-4 h-4" />
        <span v-if="saving">A guardar notas...</span>
        <span v-else>Guardar Alterações da Pauta</span>
      </button>
    </div>

    <!-- Filters Row -->
    <div class="bg-white rounded-2xl p-4 shadow-sm border border-slate-100 grid grid-cols-1 sm:grid-cols-3 gap-4">
      <div>
        <label class="block text-xs font-bold text-slate-700 mb-1">Turma & Disciplina</label>
        <select
          v-model="selectedClassroomSubject"
          @change="loadMinipauta"
          class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-bold text-slate-800"
        >
          <option v-for="cs in classroomSubjects" :key="cs.id" :value="cs.id">
            {{ cs.subject_name }} • {{ cs.classroom_name || 'Turma A' }} ({{ cs.teacher_name || 'Professor' }})
          </option>
        </select>
      </div>

      <div>
        <label class="block text-xs font-bold text-slate-700 mb-1">Período / Trimestre</label>
        <select
          v-model="selectedTerm"
          @change="loadMinipauta"
          class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-bold text-slate-800"
        >
          <option v-for="t in terms" :key="t.id" :value="t.id">
            {{ t.name }}
          </option>
        </select>
      </div>

      <div class="flex items-end">
        <div class="p-2.5 bg-indigo-50/70 rounded-xl border border-indigo-100 text-[11px] text-indigo-900 w-full flex items-center justify-between">
          <span class="font-bold">Escala de Avaliação:</span>
          <span class="font-extrabold text-indigo-700">0.0 a 20.0 Valores</span>
        </div>
      </div>
    </div>

    <!-- Closed Term Notice Banner -->
    <div v-if="pautaData.is_term_closed" class="p-4 bg-amber-50 border border-amber-300 rounded-2xl text-amber-900 text-xs font-bold flex items-center gap-3">
      <Lock class="w-5 h-5 text-amber-700 shrink-0" />
      <div>
        <p class="font-black uppercase tracking-wider text-amber-800">Trimestre Encerrado & Homologado</p>
        <p class="text-[11px] font-normal text-amber-700 mt-0.5">
          As notas deste período estão bloqueadas para edição em conformidade com as deliberações do Conselho de Turma. Alterações requerem autorização da Direção.
        </p>
      </div>
    </div>

    <!-- Interactive Minipauta Table -->
    <div class="bg-white rounded-3xl shadow-sm border border-slate-100 overflow-hidden">
      <div class="p-5 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
        <div>
          <h2 class="text-sm font-extrabold text-slate-800">
            Minipauta Oficial • {{ pautaData.subject_name || 'Disciplina' }}
          </h2>
          <p class="text-xs text-slate-400">Turma: {{ pautaData.classroom_name || 'Turma A' }} • Professor: {{ pautaData.teacher_name || 'Docente' }}</p>
        </div>
        <button
          @click="window.print()"
          class="px-3 py-1.5 bg-white border border-slate-200 text-slate-700 font-bold text-xs rounded-xl hover:bg-slate-50 transition-colors flex items-center gap-1.5"
        >
          <Printer class="w-3.5 h-3.5" />
          Imprimir Pauta
        </button>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs">
          <thead>
            <tr class="bg-slate-50 border-b border-slate-100 text-slate-500 uppercase font-bold text-[11px]">
              <th class="py-3 px-5 w-24">Nº Proc.</th>
              <th class="py-3 px-5">Nome do Aluno</th>
              <!-- Dynamic Evaluation Columns (MAC, PP, PT) -->
              <th v-for="et in pautaData.evaluation_types" :key="et.id" class="py-3 px-4 text-center w-28">
                {{ et.code }}
                <span class="block text-[9px] font-normal text-slate-400 lowercase">{{ et.name }}</span>
              </th>
              <th class="py-3 px-4 text-center w-28 font-extrabold text-indigo-700">Média Trim.</th>
              <th class="py-3 px-5 text-right w-28">Apreciação</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-slate-700 font-medium">
            <tr v-for="st in pautaData.students" :key="st.enrollment_id" class="hover:bg-slate-50/60 transition-colors">
              <td class="py-3.5 px-5 font-mono font-bold text-slate-500 text-[11px]">
                {{ st.student_number }}
              </td>
              <td class="py-3.5 px-5 font-bold text-slate-800">
                {{ st.full_name }}
              </td>
              <!-- Grade Inputs for each Evaluation Type -->
              <td v-for="et in pautaData.evaluation_types" :key="et.id" class="py-3.5 px-3 text-center">
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  max="20"
                  :disabled="pautaData.is_term_closed && !authStore.isAdmin"
                  v-model.number="st.grades[et.code]"
                  @input="recalculateStudentAverage(st)"
                  class="w-20 px-2.5 py-1.5 text-center font-bold text-xs bg-slate-50 border border-slate-200 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:bg-white text-slate-800 disabled:opacity-60 disabled:bg-slate-100"
                  :placeholder="'0.0'"
                />
              </td>
              <!-- Calculated Term Average -->
              <td class="py-3.5 px-4 text-center">
                <span
                  class="px-3 py-1 rounded-lg font-black text-xs font-mono"
                  :class="st.term_average >= 9.5 ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : (st.term_average !== null ? 'bg-rose-50 text-rose-700 border border-rose-200' : 'bg-slate-100 text-slate-400')"
                >
                  {{ st.term_average !== null ? st.term_average : '-' }}
                </span>
              </td>
              <!-- MED Angola Qualitative & Status Badge -->
              <td class="py-3.5 px-5 text-right space-x-1.5">
                <span
                  v-if="st.qualitative && st.qualitative !== 'Pendente'"
                  class="px-2 py-0.5 rounded text-[10px] font-bold"
                  :class="st.term_average >= 9.5 ? 'bg-indigo-50 text-indigo-700' : 'bg-amber-50 text-amber-700'"
                >
                  {{ st.qualitative }}
                </span>
                <span
                  class="px-2 py-0.5 rounded-full text-[10px] font-black uppercase"
                  :class="st.term_average >= 9.5 ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : (st.term_average !== null ? 'bg-rose-50 text-rose-700 border border-rose-200' : 'bg-slate-100 text-slate-500')"
                >
                  {{ st.status }}
                </span>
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
import { useAuthStore } from '@/stores/auth'
import apiClient from '@/api/client'
import { Award, Save, CheckCircle2, Printer, Lock } from 'lucide-vue-next'

const authStore = useAuthStore()
const classroomSubjects = ref([])
const terms = ref([])
const selectedClassroomSubject = ref(null)
const selectedTerm = ref(null)
const pautaData = ref({
  subject_name: '',
  classroom_name: '',
  teacher_name: '',
  evaluation_types: [],
  students: []
})
const saving = ref(false)
const saveSuccess = ref(false)

onMounted(async () => {
  try {
    const [resCS, resTerms] = await Promise.all([
      apiClient.get('/api/academic/classroom-subjects/'),
      apiClient.get('/api/academic/terms/')
    ])
    classroomSubjects.value = resCS.data
    terms.value = resTerms.data

    if (resCS.data.length > 0) {
      selectedClassroomSubject.value = resCS.data[0].id
    }
    if (resTerms.data.length > 0) {
      selectedTerm.value = resTerms.data[0].id
    }

    if (selectedClassroomSubject.value && selectedTerm.value) {
      await loadMinipauta()
    }
  } catch (err) {
    console.error('Error loading subjects and terms', err)
  }
})

async function loadMinipauta() {
  if (!selectedClassroomSubject.value || !selectedTerm.value) return
  saveSuccess.value = false
  try {
    const res = await apiClient.get('/api/evaluations/grades/minipauta/', {
      params: {
        classroom_subject: selectedClassroomSubject.value,
        term: selectedTerm.value
      }
    })
    pautaData.value = res.data
  } catch (err) {
    console.error('Error loading minipauta', err)
  }
}

function recalculateStudentAverage(st) {
  const scores = Object.values(st.grades).filter(v => v !== null && v !== undefined && v !== '')
  if (scores.length > 0) {
    const sum = scores.reduce((acc, curr) => acc + Number(curr), 0)
    st.term_average = Math.round((sum / scores.length) * 10) / 10
  } else {
    st.term_average = null
  }
}

async function saveBulkGrades() {
  saving.value = true
  saveSuccess.value = false

  const gradesList = []
  for (const st of pautaData.value.students) {
    for (const et of pautaData.value.evaluation_types) {
      gradesList.push({
        enrollment: st.enrollment_id,
        evaluation_type: et.id,
        score: st.grades[et.code]
      })
    }
  }

  try {
    await apiClient.post('/api/evaluations/grades/bulk_save/', {
      classroom_subject: selectedClassroomSubject.value,
      term: selectedTerm.value,
      grades: gradesList
    })
    saveSuccess.value = true
    setTimeout(() => {
      saveSuccess.value = false
    }, 4000)
  } catch (err) {
    alert('Erro ao guardar notas: ' + err.message)
  } finally {
    saving.value = false
  }
}
</script>
