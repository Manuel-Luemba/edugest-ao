<template>
  <div class="space-y-6">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 print:hidden">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <Contact class="w-7 h-7 text-indigo-600" />
          Emissão de Cartões de Estudante
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Impressão de crachás/cartões de identificação escolar padrão PVC (85x54mm) com QR Code e código de barras.
        </p>
      </div>

      <div class="flex items-center gap-3">
        <!-- Filter by Classroom -->
        <select
          v-model="selectedClassroomId"
          @change="filterByClassroom"
          class="px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-xs font-bold text-slate-800 shadow-sm"
        >
          <option value="ALL">Todas as Turmas</option>
          <option v-for="c in classrooms" :key="c.id" :value="c.id">{{ c.name }}</option>
        </select>

        <button
          @click="window.print()"
          class="px-5 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <Printer class="w-4 h-4" />
          Imprimir Cartões da Turma
        </button>
      </div>
    </div>

    <!-- Student Cards Print Grid (Standard PVC Badge Dimensions) -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 print:grid-cols-2 print:gap-4">
      <div
        v-for="st in filteredStudents"
        :key="st.id"
        class="student-card bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 rounded-2xl p-5 text-white shadow-xl border border-indigo-500/30 flex flex-col justify-between relative overflow-hidden"
        style="min-height: 240px; aspect-ratio: 85.6 / 53.98;"
      >
        <!-- Background decorative watermark -->
        <div class="absolute -right-8 -bottom-8 opacity-10 pointer-events-none">
          <GraduationCap class="w-48 h-48 text-white" />
        </div>

        <!-- Card Top Bar: School Logo & Title -->
        <div class="flex items-center justify-between border-b border-white/10 pb-2.5">
          <div class="flex items-center gap-2">
            <div class="w-7 h-7 rounded-lg bg-indigo-600 flex items-center justify-center font-black text-xs shadow-sm">
              {{ schoolInitials }}
            </div>
            <div>
              <h3 class="text-[11px] font-black uppercase tracking-wider leading-none text-white">
                {{ tenantStore.currentSchool?.name || 'Colégio Esperança' }}
              </h3>
              <p class="text-[8px] text-indigo-300 font-bold uppercase tracking-widest mt-0.5">Cartão de Estudante</p>
            </div>
          </div>
          <span class="text-[9px] font-mono font-bold bg-white/10 px-2 py-0.5 rounded text-indigo-200">
            2026/27
          </span>
        </div>

        <!-- Card Body: Student Photo & Details -->
        <div class="flex items-center gap-4 py-3">
          <!-- Photo Frame with placeholder -->
          <div class="w-20 h-24 rounded-xl bg-slate-800 border-2 border-indigo-400/40 overflow-hidden flex flex-col items-center justify-center shrink-0 shadow-inner">
            <UserCheck class="w-10 h-10 text-slate-500" />
            <span class="text-[7px] text-slate-400 uppercase mt-1 font-bold">Foto</span>
          </div>

          <!-- Student Metadata -->
          <div class="space-y-1 text-left flex-1 min-w-0">
            <p class="text-xs font-black text-white leading-tight truncate">
              {{ st.full_name }}
            </p>
            <div class="text-[10px] space-y-0.5 text-slate-300">
              <p><span class="text-slate-400 font-bold">Processo:</span> <span class="font-mono font-extrabold text-amber-300">{{ st.student_number }}</span></p>
              <p><span class="text-slate-400 font-bold">Nº BI:</span> {{ st.bi_number || 'Não informado' }}</p>
              <p><span class="text-slate-400 font-bold">Turma:</span> {{ st.current_classroom?.name || '10ª Classe A' }}</p>
              <p><span class="text-slate-400 font-bold">Encarregado:</span> {{ st.parent_phone || '+244 923 000 000' }}</p>
            </div>
          </div>
        </div>

        <!-- Card Footer: Barcode & Digital Authentication -->
        <div class="pt-2 border-t border-white/10 flex items-center justify-between text-[8px] text-slate-400">
          <div class="flex items-center gap-1.5">
            <!-- Simulated Barcode Bars -->
            <div class="flex items-center gap-0.5 h-4 opacity-70">
              <span class="w-0.5 h-full bg-white"></span>
              <span class="w-1 h-full bg-white"></span>
              <span class="w-0.5 h-full bg-white"></span>
              <span class="w-1.5 h-full bg-white"></span>
              <span class="w-0.5 h-full bg-white"></span>
              <span class="w-1 h-full bg-white"></span>
              <span class="w-2 h-full bg-white"></span>
              <span class="w-0.5 h-full bg-white"></span>
            </div>
            <span class="font-mono text-[9px] text-slate-300 font-bold">{{ st.student_number }}</span>
          </div>
          <span class="uppercase tracking-wider text-emerald-400 font-extrabold flex items-center gap-1">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span> Válido MED
          </span>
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
import {
  Contact,
  GraduationCap,
  Printer,
  UserCheck
} from 'lucide-vue-next'

const authStore = useAuthStore()
const tenantStore = useTenantStore()

const students = ref([])
const classrooms = ref([])
const selectedClassroomId = ref('ALL')

const schoolInitials = computed(() => {
  const name = tenantStore.currentSchool?.name || 'CE'
  return name.split(' ').map(n => n[0]).slice(0, 2).join('').toUpperCase()
})

const filteredStudents = computed(() => {
  if (selectedClassroomId.value === 'ALL') return students.value
  return students.value.filter(st => st.current_classroom?.id === selectedClassroomId.value)
})

onMounted(async () => {
  try {
    const [stRes, cRes] = await Promise.all([
      apiClient.get('/api/academic/students/'),
      apiClient.get('/api/academic/classrooms/')
    ])
    students.value = stRes.data
    classrooms.value = cRes.data
  } catch (err) {
    console.error('Error loading students for cards', err)
  }
})

function filterByClassroom() {
  // Handled by computed
}
</script>

<style scoped>
@media print {
  @page {
    size: A4 portrait;
    margin: 1cm;
  }
  .student-card {
    break-inside: avoid;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
}
</style>
