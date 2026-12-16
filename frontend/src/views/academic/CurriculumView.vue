<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
        <BookOpen class="w-7 h-7 text-indigo-600" />
        Matriz Curricular & Anos Letivos
      </h1>
      <p class="text-xs text-slate-500 mt-1">
        Configuração de anos letivos, períodos (trimestres/semestres), cursos, classes e disciplinas.
      </p>
    </div>

    <!-- Tabs Header -->
    <div class="flex items-center gap-2 border-b border-slate-200">
      <button
        v-for="tab in tabs"
        :key="tab.id"
        @click="activeTab = tab.id"
        class="px-4 py-2.5 font-bold text-xs border-b-2 transition-all"
        :class="activeTab === tab.id ? 'border-indigo-600 text-indigo-600' : 'border-transparent text-slate-500 hover:text-slate-800'"
      >
        {{ tab.label }}
      </button>
    </div>

    <!-- Tab 1: Anos Letivos & Trimestres -->
    <div v-if="activeTab === 'years'" class="space-y-4">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div v-for="y in academicYears" :key="y.id" class="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
          <div class="flex items-center justify-between">
            <h2 class="text-lg font-black text-slate-800">{{ y.name }}</h2>
            <span v-if="y.is_current" class="px-2.5 py-1 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
              Ano Letivo Corrente
            </span>
          </div>
          <p class="text-xs text-slate-400 mt-1">Vigência: {{ y.start_date }} até {{ y.end_date }}</p>

          <div class="mt-4 pt-4 border-t border-slate-100">
            <h3 class="text-xs font-bold text-slate-700 mb-2">Períodos / Trimestres:</h3>
            <div class="space-y-2">
              <div v-for="t in y.terms" :key="t.id" class="flex items-center justify-between p-2.5 rounded-xl bg-slate-50 text-xs">
                <span class="font-bold text-slate-800">{{ t.name }}</span>
                <span class="text-slate-500 text-[11px]">{{ t.start_date }} a {{ t.end_date }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Tab 2: Cursos e Classes -->
    <div v-if="activeTab === 'courses'" class="space-y-4">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div v-for="c in courses" :key="c.id" class="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
          <div class="flex items-center justify-between">
            <div>
              <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-indigo-50 text-indigo-700 uppercase">
                {{ c.code || 'CURSO' }}
              </span>
              <h2 class="text-base font-black text-slate-800 mt-1">{{ c.name }}</h2>
            </div>
          </div>
          <p class="text-xs text-slate-500 mt-2">{{ c.description || 'Sem descrição' }}</p>

          <div class="mt-4 pt-4 border-t border-slate-100">
            <h3 class="text-xs font-bold text-slate-700 mb-2">Classes do Curso:</h3>
            <div class="flex flex-wrap gap-2">
              <span
                v-for="g in gradeLevels.filter(x => x.course === c.id)"
                :key="g.id"
                class="px-3 py-1 rounded-xl bg-slate-100 text-slate-800 text-xs font-bold"
              >
                {{ g.name }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Tab 3: Disciplinas -->
    <div v-if="activeTab === 'subjects'" class="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
      <h2 class="text-sm font-extrabold text-slate-800 mb-4">Catálogo de Disciplinas Registadas</h2>
      <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3">
        <div v-for="s in subjects" :key="s.id" class="p-3.5 rounded-2xl bg-slate-50 border border-slate-100">
          <span class="px-2 py-0.5 rounded-md bg-indigo-50 text-indigo-700 text-[10px] font-bold">
            {{ s.code }}
          </span>
          <p class="text-xs font-bold text-slate-800 mt-1.5">{{ s.name }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import apiClient from '@/api/client'
import { BookOpen } from 'lucide-vue-next'

const tabs = [
  { id: 'years', label: 'Anos Letivos & Períodos' },
  { id: 'courses', label: 'Cursos & Classes' },
  { id: 'subjects', label: 'Disciplinas' },
]
const activeTab = ref('years')

const academicYears = ref([])
const courses = ref([])
const gradeLevels = ref([])
const subjects = ref([])

onMounted(async () => {
  try {
    const [resYears, resCourses, resGrades, resSubjects] = await Promise.all([
      apiClient.get('/api/academic/academic-years/'),
      apiClient.get('/api/academic/courses/'),
      apiClient.get('/api/academic/grade-levels/'),
      apiClient.get('/api/academic/subjects/')
    ])
    academicYears.value = resYears.data
    courses.value = resCourses.data
    gradeLevels.value = resGrades.data
    subjects.value = resSubjects.data
  } catch (err) {
    console.error('Error loading curriculum', err)
  }
})
</script>
