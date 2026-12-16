<template>
  <div class="space-y-6">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <Users class="w-7 h-7 text-indigo-600" />
          Turmas & Salas de Aula
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Gestão de turmas, atribuição de diretores de turma, turnos e controlo de lotação.
        </p>
      </div>

      <button
        v-if="authStore.isAdmin"
        @click="showCreateModal = true"
        class="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center justify-center gap-2 self-start"
      >
        <Plus class="w-4 h-4" />
        Criar Nova Turma
      </button>
    </div>

    <!-- Classrooms Grid -->
    <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
      <div
        v-for="c in classrooms"
        :key="c.id"
        class="bg-white rounded-3xl p-6 shadow-sm border border-slate-100 hover:shadow-md transition-all flex flex-col justify-between"
      >
        <div>
          <!-- Header -->
          <div class="flex items-start justify-between">
            <div>
              <span class="px-2.5 py-1 rounded-lg bg-indigo-50 text-indigo-700 text-[11px] font-bold">
                {{ c.grade_level_name }}
              </span>
              <h2 class="text-lg font-black text-slate-800 mt-2">{{ c.name }}</h2>
              <p class="text-xs text-slate-400 mt-0.5">Ano Letivo: {{ c.academic_year_name }}</p>
            </div>
            <span :class="shiftBadgeClass(c.shift)" class="px-2.5 py-1 rounded-full text-[10px] font-extrabold uppercase">
              {{ c.shift }}
            </span>
          </div>

          <!-- Capacity Bar -->
          <div class="mt-5 space-y-1.5">
            <div class="flex items-center justify-between text-xs font-bold">
              <span class="text-slate-600">Lotação da Sala</span>
              <span class="text-slate-800">{{ c.total_students }} / {{ c.capacity }} Alunos</span>
            </div>
            <div class="w-full h-2 rounded-full bg-slate-100 overflow-hidden">
              <div
                class="h-full bg-indigo-600 rounded-full transition-all"
                :style="{ width: `${Math.min((c.total_students / c.capacity) * 100, 100)}%` }"
              ></div>
            </div>
          </div>

          <!-- Metadata info -->
          <div class="mt-5 pt-4 border-t border-slate-100 space-y-2 text-xs">
            <div class="flex items-center justify-between text-slate-600">
              <span class="flex items-center gap-1.5 text-slate-400">
                <DoorOpen class="w-4 h-4" /> Sala:
              </span>
              <span class="font-bold text-slate-800">{{ c.room_number || 'Sem sala' }}</span>
            </div>
            <div class="flex items-center justify-between text-slate-600">
              <span class="flex items-center gap-1.5 text-slate-400">
                <UserCheck class="w-4 h-4" /> Diretor de Turma:
              </span>
              <span class="font-bold text-slate-800">{{ c.head_teacher_name || 'Não atribuído' }}</span>
            </div>
            <div class="flex items-center justify-between text-slate-600">
              <span class="flex items-center gap-1.5 text-slate-400">
                <BookOpen class="w-4 h-4" /> Disciplinas:
              </span>
              <span class="font-bold text-indigo-600">{{ c.subjects?.length || 0 }} ativas</span>
            </div>
          </div>
        </div>

        <!-- Action Links -->
        <div class="mt-6 pt-4 border-t border-slate-100 flex items-center justify-between gap-2">
          <router-link
            :to="`/notas?classroom=${c.id}`"
            class="flex-1 py-2 text-center bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold text-xs rounded-xl transition-colors"
          >
            Lançar Notas
          </router-link>
          <router-link
            :to="`/presencas?classroom=${c.id}`"
            class="flex-1 py-2 text-center bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs rounded-xl transition-colors"
          >
            Diário Faltas
          </router-link>
        </div>
      </div>
    </div>

    <!-- Modal: Criar Nova Turma -->
    <Modal v-model="showCreateModal" title="Cadastrar Nova Turma">
      <form @submit.prevent="handleCreateClassroom" class="space-y-4">
        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Nome da Turma</label>
          <input
            v-model="newClassroom.name"
            type="text"
            required
            placeholder="Ex: Turma C ou 10ª B"
            class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
          />
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Ano Letivo</label>
            <select
              v-model="newClassroom.academic_year"
              required
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            >
              <option v-for="y in academicYears" :key="y.id" :value="y.id">{{ y.name }}</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Classe / Nível</label>
            <select
              v-model="newClassroom.grade_level"
              required
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            >
              <option v-for="g in gradeLevels" :key="g.id" :value="g.id">{{ g.name }} ({{ g.course_name }})</option>
            </select>
          </div>
        </div>

        <div class="grid grid-cols-3 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Turno</label>
            <select
              v-model="newClassroom.shift"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            >
              <option value="MANHA">Manhã</option>
              <option value="TARDE">Tarde</option>
              <option value="NOITE">Noite</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Sala</label>
            <input
              v-model="newClassroom.room_number"
              type="text"
              placeholder="Ex: Sala 04"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            />
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Capacidade</label>
            <input
              v-model="newClassroom.capacity"
              type="number"
              required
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
            class="px-5 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all"
          >
            Guardar Turma
          </button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import apiClient from '@/api/client'
import Modal from '@/components/common/Modal.vue'
import { Users, Plus, DoorOpen, UserCheck, BookOpen } from 'lucide-vue-next'

const authStore = useAuthStore()

const classrooms = ref([])
const academicYears = ref([])
const gradeLevels = ref([])
const showCreateModal = ref(false)

const newClassroom = ref({
  name: '',
  academic_year: null,
  grade_level: null,
  shift: 'MANHA',
  room_number: '',
  capacity: 40,
})

onMounted(async () => {
  await loadData()
})

async function loadData() {
  try {
    const [resClasses, resYears, resGrades] = await Promise.all([
      apiClient.get('/api/academic/classrooms/'),
      apiClient.get('/api/academic/academic-years/'),
      apiClient.get('/api/academic/grade-levels/')
    ])
    classrooms.value = resClasses.data
    academicYears.value = resYears.data
    gradeLevels.value = resGrades.data
    if (resYears.data.length > 0) {
      newClassroom.value.academic_year = resYears.data[0].id
    }
    if (resGrades.data.length > 0) {
      newClassroom.value.grade_level = resGrades.data[0].id
    }
  } catch (err) {
    console.error('Error loading classrooms', err)
  }
}

async function handleCreateClassroom() {
  try {
    await apiClient.post('/api/academic/classrooms/', newClassroom.value)
    showCreateModal.value = false
    await loadData()
  } catch (err) {
    alert('Erro ao criar turma: ' + err.message)
  }
}

function shiftBadgeClass(shift) {
  if (shift === 'MANHA') return 'bg-amber-50 text-amber-700 border border-amber-200'
  if (shift === 'TARDE') return 'bg-sky-50 text-sky-700 border border-sky-200'
  return 'bg-purple-50 text-purple-700 border border-purple-200'
}
</script>
