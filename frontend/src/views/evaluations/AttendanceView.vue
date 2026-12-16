<template>
  <div class="space-y-6">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <CalendarCheck class="w-7 h-7 text-indigo-600" />
          Diário de Chamada & Faltas
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Registo de assiduidade diária por aula, faltas justificadas e controlo de frequência.
        </p>
      </div>

      <button
        @click="saveAttendances"
        :disabled="saving || students.length === 0"
        class="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center justify-center gap-2 self-start"
      >
        <Save class="w-4 h-4" />
        <span v-if="saving">A guardar...</span>
        <span v-else>Guardar Folha de Presenças</span>
      </button>
    </div>

    <!-- Filter selectors -->
    <div class="bg-white rounded-2xl p-4 shadow-sm border border-slate-100 grid grid-cols-1 sm:grid-cols-3 gap-4">
      <div>
        <label class="block text-xs font-bold text-slate-700 mb-1">Turma & Disciplina</label>
        <select
          v-model="selectedClassroomSubject"
          @change="loadStudentsForClassroom"
          class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-bold"
        >
          <option v-for="cs in classroomSubjects" :key="cs.id" :value="cs.id">
            {{ cs.subject_name }} • {{ cs.classroom_name || 'Turma' }}
          </option>
        </select>
      </div>

      <div>
        <label class="block text-xs font-bold text-slate-700 mb-1">Data da Aula</label>
        <input
          v-model="attendanceDate"
          type="date"
          @change="loadStudentsForClassroom"
          class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
        />
      </div>

      <div class="flex items-end gap-2">
        <button
          @click="markAll('PRESENT')"
          class="flex-1 py-2 bg-emerald-50 hover:bg-emerald-100 text-emerald-800 font-bold text-xs rounded-xl border border-emerald-200 transition-colors"
        >
          ✓ Marcar Todos Presentes
        </button>
      </div>
    </div>

    <div v-if="saveSuccess" class="p-3.5 bg-emerald-50 border border-emerald-200 rounded-2xl text-emerald-800 text-xs font-bold flex items-center gap-2">
      <CheckCircle2 class="w-4 h-4 text-emerald-600" />
      Presenças registadas com sucesso para a data selecionada!
    </div>

    <!-- Attendance Sheet Table -->
    <div class="bg-white rounded-3xl shadow-sm border border-slate-100 overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs">
          <thead>
            <tr class="bg-slate-50/80 border-b border-slate-100 text-slate-400 uppercase font-semibold">
              <th class="py-3 px-5">Nº Proc.</th>
              <th class="py-3 px-5">Aluno</th>
              <th class="py-3 px-5 text-center">Estado de Presença</th>
              <th class="py-3 px-5">Observação / Justificativa</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-slate-700 font-medium">
            <tr v-for="st in students" :key="st.enrollment_id" class="hover:bg-slate-50/60 transition-colors">
              <td class="py-3.5 px-5 font-mono font-bold text-slate-500">{{ st.student_number }}</td>
              <td class="py-3.5 px-5 font-bold text-slate-800">{{ st.full_name }}</td>
              <td class="py-3.5 px-5">
                <div class="flex items-center justify-center gap-2">
                  <button
                    type="button"
                    @click="st.status = 'PRESENT'"
                    class="px-3 py-1.5 rounded-xl font-bold text-xs transition-all"
                    :class="st.status === 'PRESENT' ? 'bg-emerald-600 text-white shadow-sm' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'"
                  >
                    Presente
                  </button>
                  <button
                    type="button"
                    @click="st.status = 'ABSENT'"
                    class="px-3 py-1.5 rounded-xl font-bold text-xs transition-all"
                    :class="st.status === 'ABSENT' ? 'bg-rose-600 text-white shadow-sm' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'"
                  >
                    Falta
                  </button>
                  <button
                    type="button"
                    @click="st.status = 'JUSTIFIED'"
                    class="px-3 py-1.5 rounded-xl font-bold text-xs transition-all"
                    :class="st.status === 'JUSTIFIED' ? 'bg-amber-600 text-white shadow-sm' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'"
                  >
                    Justificada
                  </button>
                </div>
              </td>
              <td class="py-3.5 px-5">
                <input
                  v-model="st.notes"
                  type="text"
                  placeholder="Motivo da ausência (opcional)"
                  class="w-full px-3 py-1 bg-slate-50 border border-slate-200 rounded-lg text-xs font-medium focus:ring-1 focus:ring-indigo-500"
                />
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
import { CalendarCheck, Save, CheckCircle2 } from 'lucide-vue-next'

const classroomSubjects = ref([])
const selectedClassroomSubject = ref(null)
const attendanceDate = ref(new Date().toISOString().split('T')[0])
const students = ref([])
const saving = ref(false)
const saveSuccess = ref(false)

onMounted(async () => {
  try {
    const resCS = await apiClient.get('/api/academic/classroom-subjects/')
    classroomSubjects.value = resCS.data
    if (resCS.data.length > 0) {
      selectedClassroomSubject.value = resCS.data[0].id
      await loadStudentsForClassroom()
    }
  } catch (err) {
    console.error('Error loading classroom subjects', err)
  }
})

async function loadStudentsForClassroom() {
  if (!selectedClassroomSubject.value) return
  try {
    const csObj = classroomSubjects.value.find(x => x.id === selectedClassroomSubject.value)
    if (!csObj) return

    const resStudents = await apiClient.get(`/api/academic/classrooms/${csObj.classroom}/students/`)
    students.value = resStudents.data.map(enr => ({
      enrollment_id: enr.id,
      student_number: enr.student_details?.student_number || 'N/A',
      full_name: enr.student_details?.full_name || 'Aluno',
      status: 'PRESENT',
      notes: ''
    }))
  } catch (err) {
    console.error('Error loading students', err)
  }
}

function markAll(status) {
  students.value.forEach(s => s.status = status)
}

async function saveAttendances() {
  saving.value = true
  saveSuccess.value = false
  try {
    const attendancesPayload = students.value.map(s => ({
      enrollment: s.enrollment_id,
      status: s.status,
      notes: s.notes
    }))

    await apiClient.post('/api/evaluations/attendances/bulk_save/', {
      classroom_subject: selectedClassroomSubject.value,
      date: attendanceDate.value,
      attendances: attendancesPayload
    })

    saveSuccess.value = true
    setTimeout(() => {
      saveSuccess.value = false
    }, 4000)
  } catch (err) {
    alert('Erro ao registar presenças: ' + err.message)
  } finally {
    saving.value = false
  }
}
</script>
