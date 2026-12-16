<template>
  <div class="space-y-6">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 print:hidden">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <CalendarDays class="w-7 h-7 text-indigo-600" />
          Horários Escolares & Grade Semanal
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Distribuição semanal de aulas, salas, laboratórios e tempos lectivos por turma.
        </p>
      </div>

      <div class="flex items-center gap-3">
        <!-- Classroom selector -->
        <select
          v-model="selectedClassroomId"
          @change="loadSchedules"
          class="px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-xs font-bold text-slate-800 shadow-sm"
        >
          <option v-for="c in classrooms" :key="c.id" :value="c.id">
            {{ c.name }} ({{ c.grade_level_name }})
          </option>
        </select>

        <button
          v-if="authStore.isAdmin"
          @click="openAddSlotModal"
          class="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <Plus class="w-4 h-4" />
          Adicionar Tempo Lectivo
        </button>

        <button
          @click="window.print()"
          class="px-4 py-2 bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <Printer class="w-4 h-4" />
          Imprimir Horário
        </button>
      </div>
    </div>

    <!-- Printable Weekly Timetable Grid -->
    <div class="bg-white rounded-3xl p-6 sm:p-8 shadow-sm border border-slate-200">
      <!-- Header for print -->
      <div class="border-b border-slate-200 pb-4 mb-6 flex items-center justify-between">
        <div>
          <h2 class="text-lg font-black text-slate-900 uppercase">
            {{ tenantStore.currentSchool?.name || 'Colégio Esperança Internacional' }}
          </h2>
          <p class="text-xs text-slate-500 font-medium">
            Horário Semanal • {{ currentClassroom?.name || 'Turma Selecionada' }} ({{ currentClassroom?.shift }})
          </p>
        </div>
        <div class="text-right">
          <span class="px-3 py-1 bg-indigo-50 text-indigo-700 font-extrabold text-[11px] rounded-lg">
            Ano Lectivo {{ currentClassroom?.academic_year_name || '2026/2027' }}
          </span>
        </div>
      </div>

      <!-- Weekly Schedule Grid (Columns: Seg a Sex) -->
      <div class="grid grid-cols-1 md:grid-cols-5 gap-4">
        <div
          v-for="day in daysOfWeek"
          :key="day.id"
          class="bg-slate-50 rounded-2xl p-4 border border-slate-200/80 flex flex-col"
        >
          <!-- Day Header -->
          <div class="pb-3 border-b border-slate-200 flex items-center justify-between mb-3">
            <span class="text-xs font-black text-slate-800 uppercase tracking-wider">{{ day.name }}</span>
            <span class="text-[10px] font-bold text-slate-400 bg-white px-2 py-0.5 rounded-full border border-slate-200">
              {{ getSlotsForDay(day.id).length }} aulas
            </span>
          </div>

          <!-- Slots Container -->
          <div class="space-y-3 flex-1">
            <div
              v-for="slot in getSlotsForDay(day.id)"
              :key="slot.id"
              class="bg-white p-3 rounded-xl border border-slate-200/90 shadow-sm hover:border-indigo-300 transition-all group relative"
            >
              <div class="flex items-center justify-between text-[10px] text-indigo-600 font-mono font-bold mb-1">
                <span>{{ slot.start_time.slice(0, 5) }} - {{ slot.end_time.slice(0, 5) }}</span>
                <span v-if="slot.room" class="bg-slate-100 text-slate-600 px-1.5 py-0.5 rounded text-[9px] font-medium font-sans">
                  {{ slot.room }}
                </span>
              </div>

              <h4 class="text-xs font-extrabold text-slate-900 group-hover:text-indigo-600 transition-colors">
                {{ slot.subject_name }}
              </h4>

              <div class="mt-2 flex items-center gap-1.5 text-[11px] text-slate-500">
                <UserCheck class="w-3.5 h-3.5 text-slate-400" />
                <span class="truncate">{{ slot.teacher_name || 'Docente a atribuir' }}</span>
              </div>

              <!-- Delete Slot (Admin only) -->
              <button
                v-if="authStore.isAdmin"
                @click="deleteSlot(slot.id)"
                class="absolute top-2 right-2 opacity-0 group-hover:opacity-100 p-1 text-rose-500 hover:bg-rose-50 rounded-lg transition-all print:hidden"
                title="Remover tempo lectivo"
              >
                <Trash2 class="w-3.5 h-3.5" />
              </button>
            </div>

            <!-- Empty slot placeholder -->
            <div
              v-if="getSlotsForDay(day.id).length === 0"
              class="h-28 rounded-xl border-2 border-dashed border-slate-200 flex flex-col items-center justify-center text-center p-3"
            >
              <Clock class="w-5 h-5 text-slate-300 mb-1" />
              <span class="text-[11px] text-slate-400 font-medium">Sem aulas agendadas</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal: Adicionar Tempo Lectivo -->
    <Modal v-model="showAddModal" title="Adicionar Tempo Lectivo ao Horário">
      <form @submit.prevent="saveSlot" class="space-y-4">
        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Dia da Semana</label>
          <select
            v-model="slotForm.day_of_week"
            required
            class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold"
          >
            <option v-for="d in daysOfWeek" :key="d.id" :value="d.id">{{ d.name }}</option>
          </select>
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Hora de Início</label>
            <input
              v-model="slotForm.start_time"
              type="time"
              required
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-medium"
            />
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Hora de Término</label>
            <input
              v-model="slotForm.end_time"
              type="time"
              required
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-medium"
            />
          </div>
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Disciplina</label>
          <select
            v-model="slotForm.subject"
            required
            class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold"
          >
            <option v-for="s in subjects" :key="s.id" :value="s.id">{{ s.name }} ({{ s.code }})</option>
          </select>
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Professor Responsável</label>
            <select
              v-model="slotForm.teacher"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs"
            >
              <option :value="null">Sem atribuição direta</option>
              <option v-for="t in teachers" :key="t.id" :value="t.id">{{ t.full_name }}</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Sala / Laboratório</label>
            <input
              v-model="slotForm.room"
              type="text"
              placeholder="Ex: Sala 104, Lab Química"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs"
            />
          </div>
        </div>

        <div class="pt-4 flex items-center justify-end gap-3 border-t border-slate-100">
          <button
            type="button"
            @click="showAddModal = false"
            class="px-4 py-2 border border-slate-200 text-slate-600 font-bold text-xs rounded-xl"
          >
            Cancelar
          </button>
          <button
            type="submit"
            class="px-5 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all"
          >
            Guardar no Horário
          </button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useTenantStore } from '@/stores/tenant'
import apiClient from '@/api/client'
import Modal from '@/components/common/Modal.vue'
import {
  CalendarDays,
  Plus,
  Printer,
  UserCheck,
  Clock,
  Trash2
} from 'lucide-vue-next'

const authStore = useAuthStore()
const tenantStore = useTenantStore()

const classrooms = ref([])
const selectedClassroomId = ref(null)
const schedules = ref([])
const subjects = ref([])
const teachers = ref([])

const daysOfWeek = [
  { id: 1, name: 'Segunda-feira' },
  { id: 2, name: 'Terça-feira' },
  { id: 3, name: 'Quarta-feira' },
  { id: 4, name: 'Quinta-feira' },
  { id: 5, name: 'Sexta-feira' },
]

const showAddModal = ref(false)
const slotForm = ref({
  day_of_week: 1,
  start_time: '08:00',
  end_time: '09:30',
  subject: null,
  teacher: null,
  room: 'Sala 101'
})

const currentClassroom = computed(() => {
  return classrooms.value.find(c => c.id === selectedClassroomId.value)
})

onMounted(async () => {
  try {
    const [cRes, sRes, tRes] = await Promise.all([
      apiClient.get('/api/academic/classrooms/'),
      apiClient.get('/api/academic/subjects/'),
      apiClient.get('/api/auth/users/?role=TEACHER').catch(() => ({ data: [] }))
    ])
    classrooms.value = cRes.data
    subjects.value = sRes.data
    teachers.value = tRes.data

    if (classrooms.value.length > 0) {
      selectedClassroomId.value = classrooms.value[0].id
      await loadSchedules()
    }
  } catch (err) {
    console.error('Error loading schedule requirements', err)
  }
})

async function loadSchedules() {
  if (!selectedClassroomId.value) return
  try {
    const res = await apiClient.get('/api/academic/schedules/', {
      params: { classroom: selectedClassroomId.value }
    })
    schedules.value = res.data
  } catch (err) {
    console.error('Error loading schedules', err)
  }
}

function getSlotsForDay(dayId) {
  return schedules.value
    .filter(s => s.day_of_week === dayId)
    .sort((a, b) => a.start_time.localeCompare(b.start_time))
}

function openAddSlotModal() {
  if (subjects.value.length > 0) {
    slotForm.value.subject = subjects.value[0].id
  }
  showAddModal.value = true
}

async function saveSlot() {
  try {
    await apiClient.post('/api/academic/schedules/', {
      classroom: selectedClassroomId.value,
      day_of_week: slotForm.value.day_of_week,
      start_time: slotForm.value.start_time,
      end_time: slotForm.value.end_time,
      subject: slotForm.value.subject,
      teacher: slotForm.value.teacher,
      room: slotForm.value.room,
    })
    showAddModal.value = false
    await loadSchedules()
  } catch (err) {
    alert('Erro ao guardar tempo lectivo: ' + err.message)
  }
}

async function deleteSlot(slotId) {
  if (!confirm('Deseja realmente eliminar este tempo lectivo?')) return
  try {
    await apiClient.delete(`/api/academic/schedules/${slotId}/`)
    await loadSchedules()
  } catch (err) {
    alert('Erro ao eliminar: ' + err.message)
  }
}
</script>
