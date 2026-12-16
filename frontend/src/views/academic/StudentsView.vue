<template>
  <div class="space-y-6">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <UserCheck class="w-7 h-7 text-indigo-600" />
          Alunos & Matrículas
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Registo biográfico de alunos, números de processo, dados dos encarregados, importação em massa e emissão de declarações.
        </p>
      </div>

      <div class="flex items-center gap-2.5 self-start">
        <button
          @click="showImportModal = true"
          class="px-4 py-2.5 bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <FileSpreadsheet class="w-4 h-4 text-emerald-400" />
          Importar Excel / CSV
        </button>

        <button
          @click="showCreateModal = true"
          class="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <UserPlus class="w-4 h-4" />
          Matricular Aluno
        </button>
      </div>
    </div>

    <!-- Notification Toast if import succeeded -->
    <div v-if="importResult" class="p-4 bg-emerald-50 border border-emerald-200 rounded-2xl flex items-center justify-between gap-3 text-xs text-emerald-900">
      <div class="flex items-center gap-2.5">
        <CheckCircle2 class="w-5 h-5 text-emerald-600 shrink-0" />
        <div>
          <p class="font-black text-sm text-emerald-900">Importação Concluída com Sucesso!</p>
          <p class="font-medium text-emerald-700 mt-0.5">
            {{ importResult.created_students }} novos alunos cadastrados • {{ importResult.updated_students }} atualizados • {{ importResult.enrollments_created }} matrículas atribuídas.
          </p>
        </div>
      </div>
      <button @click="importResult = null" class="text-emerald-700 font-extrabold hover:text-emerald-900">&times;</button>
    </div>

    <!-- Search & Filter Bar -->
    <div class="bg-white rounded-2xl p-4 shadow-sm border border-slate-100 flex items-center justify-between gap-4">
      <div class="relative flex-1 max-w-md">
        <Search class="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
        <input
          v-model="searchQuery"
          @input="handleSearch"
          type="text"
          placeholder="Pesquisar por nome ou nº de processo..."
          class="w-full pl-10 pr-4 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
        />
      </div>

      <span class="text-xs font-bold text-slate-500">
        {{ students.length }} Alunos Registados
      </span>
    </div>

    <!-- Students Table -->
    <div class="bg-white rounded-3xl shadow-sm border border-slate-100 overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs">
          <thead>
            <tr class="bg-slate-50/80 border-b border-slate-100 text-slate-400 uppercase font-semibold">
              <th class="py-3 px-5">Nº Processo</th>
              <th class="py-3 px-5">Aluno</th>
              <th class="py-3 px-5">Gênero</th>
              <th class="py-3 px-5">Naturalidade</th>
              <th class="py-3 px-5">Turma Atual</th>
              <th class="py-3 px-5">Encarregado</th>
              <th class="py-3 px-5">Telefone</th>
              <th class="py-3 px-5 text-right">Documentos & Ações</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-slate-700 font-medium">
            <tr v-for="s in students" :key="s.id" class="hover:bg-slate-50/60 transition-colors">
              <td class="py-4 px-5">
                <span class="px-2.5 py-1 rounded-lg bg-indigo-50 text-indigo-700 font-mono text-[11px] font-extrabold">
                  {{ s.student_number }}
                </span>
              </td>
              <td class="py-4 px-5 font-bold text-slate-800 flex items-center gap-3">
                <div class="w-8 h-8 rounded-full bg-slate-100 border border-slate-200 text-slate-700 font-bold flex items-center justify-center text-xs">
                  {{ s.full_name[0] }}
                </div>
                <div>
                  <p class="font-bold text-slate-800">{{ s.full_name }}</p>
                  <p class="text-[10px] text-slate-400">BI: {{ s.bi_number || 'Sem documento' }}</p>
                </div>
              </td>
              <td class="py-4 px-5">
                <span class="px-2 py-0.5 rounded text-[10px] font-bold" :class="s.gender === 'M' ? 'bg-sky-50 text-sky-700' : 'bg-rose-50 text-rose-700'">
                  {{ s.gender === 'M' ? 'Masc' : 'Fem' }}
                </span>
              </td>
              <td class="py-4 px-5 text-slate-600">{{ s.naturalidade || 'Luanda' }}</td>
              <td class="py-4 px-5">
                <span v-if="s.current_classroom" class="px-2.5 py-1 rounded-lg bg-emerald-50 text-emerald-700 font-bold text-[11px]">
                  {{ s.current_classroom.name }} ({{ s.current_classroom.grade_level }})
                </span>
                <span v-else class="text-slate-400 italic">Sem turma</span>
              </td>
              <td class="py-4 px-5">{{ s.parent_name || 'N/A' }}</td>
              <td class="py-4 px-5 font-mono text-slate-600">{{ s.parent_phone || 'N/A' }}</td>
              <td class="py-4 px-5 text-right">
                <div class="flex items-center justify-end gap-1.5">
                  <router-link
                    :to="`/declaracao?student=${s.id}`"
                    class="px-2.5 py-1.5 bg-amber-50 hover:bg-amber-100 text-amber-800 font-bold text-[11px] rounded-lg transition-colors flex items-center gap-1"
                    title="Emitir Declaração com QR Code"
                  >
                    <QrCode class="w-3.5 h-3.5 text-amber-600" />
                    Declaração
                  </router-link>
                  <router-link
                    :to="`/boletim?student=${s.id}`"
                    class="px-2.5 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold text-[11px] rounded-lg transition-colors"
                  >
                    Boletim
                  </router-link>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal: Importar Alunos via Excel/CSV -->
    <Modal v-model="showImportModal" title="Importar Lista de Alunos (Excel / CSV)">
      <form @submit.prevent="handleImportFile" class="space-y-4">
        <!-- Download Template Info -->
        <div class="p-3.5 bg-indigo-50/70 border border-indigo-100 rounded-2xl flex items-center justify-between text-xs">
          <div>
            <p class="font-extrabold text-indigo-900">Modelo Oficial de Importação</p>
            <p class="text-indigo-700 text-[11px] mt-0.5">Descarregue o modelo com as colunas certas para preencher.</p>
          </div>
          <button
            type="button"
            @click="downloadTemplate"
            class="px-3 py-1.5 bg-white border border-indigo-200 text-indigo-700 font-bold text-[11px] rounded-xl hover:bg-indigo-50 transition-colors flex items-center gap-1.5 shadow-sm"
          >
            <Download class="w-3.5 h-3.5 text-indigo-600" />
            Baixar Modelo .CSV
          </button>
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Selecionar Ficheiro (.csv ou .xlsx)</label>
          <input
            type="file"
            accept=".csv, .xlsx, .xls"
            required
            @change="selectedFile = $event.target.files[0]"
            class="w-full px-3.5 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs font-medium focus:ring-2 focus:ring-indigo-500"
          />
          <p class="text-[10px] text-slate-400 mt-1">Formatos suportados: CSV (separado por vírgula ou ponto-e-vírgula) e Excel (.xlsx)</p>
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Matricular Automaticamente na Turma (Opcional):</label>
          <select
            v-model="importClassroomId"
            class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
          >
            <option :value="null">-- Usar turma especificada na planilha (ou deixar pendente) --</option>
            <option v-for="c in classrooms" :key="c.id" :value="c.id">
              {{ c.name }} ({{ c.grade_level_name }} - {{ c.shift }})
            </option>
          </select>
        </div>

        <div class="pt-4 flex items-center justify-end gap-3 border-t border-slate-100">
          <button
            type="button"
            @click="showImportModal = false"
            class="px-4 py-2 border border-slate-200 text-slate-600 font-bold text-xs rounded-xl hover:bg-slate-50"
          >
            Cancelar
          </button>
          <button
            type="submit"
            :disabled="importing || !selectedFile"
            class="px-5 py-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
          >
            <span v-if="importing">A processar ficheiro...</span>
            <span v-else>Importar Alunos Agora</span>
          </button>
        </div>
      </form>
    </Modal>

    <!-- Modal: Nova Matrícula Manual -->
    <Modal v-model="showCreateModal" title="Ficha de Inscrição e Matrícula de Aluno">
      <form @submit.prevent="handleCreateStudent" class="space-y-4">
        <div class="grid grid-cols-3 gap-3">
          <div class="col-span-2">
            <label class="block text-xs font-bold text-slate-700 mb-1">Nome Completo do Aluno</label>
            <input
              v-model="newStudent.full_name"
              type="text"
              required
              placeholder="Ex: João Baptista Ferreira"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            />
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Nº de Processo</label>
            <input
              v-model="newStudent.student_number"
              type="text"
              required
              placeholder="Ex: 2026010"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-mono font-medium"
            />
          </div>
        </div>

        <div class="grid grid-cols-3 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Gênero</label>
            <select
              v-model="newStudent.gender"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            >
              <option value="M">Masculino</option>
              <option value="F">Feminino</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Data Nascimento</label>
            <input
              v-model="newStudent.birth_date"
              type="date"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            />
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">BI / Certidão</label>
            <input
              v-model="newStudent.bi_number"
              type="text"
              placeholder="001293812LA049"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            />
          </div>
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Naturalidade / Província</label>
            <input
              v-model="newStudent.naturalidade"
              type="text"
              placeholder="Ex: Luanda, Huambo, Benguela"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            />
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Turma de Matrícula</label>
            <select
              v-model="selectedClassroomId"
              required
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            >
              <option v-for="c in classrooms" :key="c.id" :value="c.id">
                {{ c.name }} ({{ c.grade_level_name }} - {{ c.shift }})
              </option>
            </select>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Encarregado de Educação</label>
            <input
              v-model="newStudent.parent_name"
              type="text"
              placeholder="Nome do Pai/Mãe/Tutor"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
            />
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Telefone Encarregado</label>
            <input
              v-model="newStudent.parent_phone"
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
            class="px-5 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all"
          >
            Matricular Aluno
          </button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import apiClient from '@/api/client'
import Modal from '@/components/common/Modal.vue'
import {
  UserCheck,
  UserPlus,
  Search,
  FileSpreadsheet,
  Download,
  CheckCircle2,
  QrCode
} from 'lucide-vue-next'

const students = ref([])
const classrooms = ref([])
const searchQuery = ref('')
const showCreateModal = ref(false)
const showImportModal = ref(false)
const selectedClassroomId = ref(null)

const selectedFile = ref(null)
const importClassroomId = ref(null)
const importing = ref(false)
const importResult = ref(null)

const newStudent = ref({
  full_name: '',
  student_number: '',
  gender: 'M',
  birth_date: '2010-01-01',
  bi_number: '',
  naturalidade: 'Luanda',
  parent_name: '',
  parent_phone: '',
  address: 'Luanda',
})

onMounted(async () => {
  await loadStudents()
  const resClasses = await apiClient.get('/api/academic/classrooms/')
  classrooms.value = resClasses.data
  if (resClasses.data.length > 0) {
    selectedClassroomId.value = resClasses.data[0].id
  }
})

async function loadStudents(query = '') {
  try {
    const url = query ? `/api/academic/students/?search=${encodeURIComponent(query)}` : '/api/academic/students/'
    const res = await apiClient.get(url)
    students.value = res.data
  } catch (err) {
    console.error('Error fetching students', err)
  }
}

function handleSearch() {
  loadStudents(searchQuery.value)
}

function downloadTemplate() {
  window.open('http://127.0.0.1:8002/api/academic/students/download_template/', '_blank')
}

async function handleImportFile() {
  if (!selectedFile.value) return
  importing.value = true
  importResult.value = null

  const formData = new FormData()
  formData.append('file', selectedFile.value)
  if (importClassroomId.value) {
    formData.append('classroom', importClassroomId.value)
  }

  try {
    const res = await apiClient.post('/api/academic/students/import_file/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      }
    })
    importResult.value = res.data
    showImportModal.value = false
    selectedFile.value = null
    await loadStudents()
  } catch (err) {
    alert('Erro na importação: ' + (err.response?.data?.error || err.message))
  } finally {
    importing.value = false
  }
}

async function handleCreateStudent() {
  try {
    const res = await apiClient.post('/api/academic/students/', newStudent.value)
    const studentId = res.data.id

    // Auto-create enrollment in selected classroom
    if (selectedClassroomId.value) {
      const currentYearRes = await apiClient.get('/api/academic/academic-years/current/')
      await apiClient.post('/api/academic/enrollments/', {
        student: studentId,
        classroom: selectedClassroomId.value,
        academic_year: currentYearRes.data.id,
        status: 'ACTIVE'
      })
    }

    showCreateModal.value = false
    newStudent.value = {
      full_name: '',
      student_number: '',
      gender: 'M',
      birth_date: '2010-01-01',
      bi_number: '',
      naturalidade: 'Luanda',
      parent_name: '',
      parent_phone: '',
      address: 'Luanda',
    }
    await loadStudents()
  } catch (err) {
    alert('Erro ao registar aluno: ' + err.message)
  }
}
</script>
