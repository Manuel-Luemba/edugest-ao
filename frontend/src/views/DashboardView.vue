<template>
  <div class="space-y-8">
    <!-- Top Greeting Banner -->
    <div class="bg-gradient-to-r from-indigo-900 via-indigo-800 to-slate-900 rounded-3xl p-6 sm:p-8 text-white shadow-xl relative overflow-hidden">
      <div class="relative z-10 max-w-2xl">
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/30 border border-indigo-400/30 text-indigo-200 text-xs font-semibold mb-3">
          <span>Ano Letivo 2026/2027</span>
          <span>•</span>
          <span>1º Trimestre em Curso</span>
        </div>
        <h1 class="text-2xl sm:text-3xl font-extrabold tracking-tight">
          Olá, {{ authStore.user?.full_name || 'Gestor' }}!
        </h1>
        <p class="text-indigo-200 text-sm mt-1 leading-relaxed">
          Bem-vindo ao painel de gestão de <strong class="text-white">{{ tenantStore.currentSchool?.name || 'Colégio Esperança' }}</strong>. Todos os módulos pedagógicos, notas e finanças estão sincronizados.
        </p>
      </div>

      <!-- Quick Action Buttons -->
      <div v-if="!authStore.isStudent" class="relative z-10 mt-6 flex flex-wrap gap-3">
        <router-link
          to="/alunos"
          class="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <UserPlus class="w-4 h-4" />
          Nova Matrícula
        </router-link>
        <router-link
          to="/notas"
          class="px-4 py-2 bg-white/10 hover:bg-white/20 text-white font-bold text-xs rounded-xl border border-white/20 transition-all flex items-center gap-2"
        >
          <Award class="w-4 h-4" />
          Lançar Notas & Pautas
        </router-link>
        <router-link
          to="/financeiro"
          class="px-4 py-2 bg-white/10 hover:bg-white/20 text-white font-bold text-xs rounded-xl border border-white/20 transition-all flex items-center gap-2"
        >
          <Receipt class="w-4 h-4" />
          Registar Pagamento
        </router-link>
      </div>

      <!-- Quick Action Buttons for Students -->
      <div v-else class="relative z-10 mt-6 flex flex-wrap gap-3">
        <router-link
          to="/boletim"
          class="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <Award class="w-4 h-4" />
          Ver Meu Boletim
        </router-link>
        <router-link
          to="/horarios"
          class="px-4 py-2 bg-white/10 hover:bg-white/20 text-white font-bold text-xs rounded-xl border border-white/20 transition-all flex items-center gap-2"
        >
          <CalendarDays class="w-4 h-4" />
          Meu Horário de Aulas
        </router-link>
        <router-link
          to="/declaracao"
          class="px-4 py-2 bg-white/10 hover:bg-white/20 text-white font-bold text-xs rounded-xl border border-white/20 transition-all flex items-center gap-2"
        >
          <FileBadge class="w-4 h-4" />
          Emitir Declaração Digital
        </router-link>
      </div>
    </div>

    <!-- 4 Key Metrics Cards -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
      <StatCard
        title="Alunos Matriculados"
        :value="stats.totalStudents"
        subtitle="em relação ao ano anterior"
        trend="+12%"
        variant="indigo"
      >
        <template #icon>
          <GraduationCap class="w-6 h-6 text-indigo-600" />
        </template>
      </StatCard>

      <StatCard
        title="Turmas Ativas"
        :value="stats.totalClassrooms"
        subtitle="capacidade ocupada média: 88%"
        variant="sky"
      >
        <template #icon>
          <Users class="w-6 h-6 text-sky-600" />
        </template>
      </StatCard>

      <StatCard
        title="Receita Arrecadada"
        :value="formatCurrency(stats.totalPaid)"
        subtitle="taxa de adimplência: 85%"
        trend="+18%"
        variant="emerald"
      >
        <template #icon>
          <CreditCard class="w-6 h-6 text-emerald-600" />
        </template>
      </StatCard>

      <StatCard
        title="Assiduidade Global"
        value="96.2%"
        subtitle="presenças no 1º trimestre"
        trend="+2.4%"
        variant="amber"
      >
        <template #icon>
          <CheckCircle2 class="w-6 h-6 text-amber-600" />
        </template>
      </StatCard>
    </div>

    <!-- Content Grid: Left (Classrooms & Mini-Pauta snapshot) & Right (Finance & Announcements) -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Left 2 Cols: Classrooms and Students Overview -->
      <div class="lg:col-span-2 space-y-6">
        <div class="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
          <div class="flex items-center justify-between mb-5">
            <div>
              <h2 class="text-base font-extrabold text-slate-800">Turmas em Andamento</h2>
              <p class="text-xs text-slate-400">Turmas, classes, turnos e diretores responsáveis</p>
            </div>
            <router-link to="/turmas" class="text-xs font-bold text-indigo-600 hover:text-indigo-800">
              Ver Todas &rarr;
            </router-link>
          </div>

          <div class="overflow-x-auto">
            <table class="w-full text-left text-xs">
              <thead>
                <tr class="border-b border-slate-100 text-slate-400 uppercase font-semibold">
                  <th class="pb-3 font-semibold">Turma</th>
                  <th class="pb-3 font-semibold">Classe / Curso</th>
                  <th class="pb-3 font-semibold">Turno</th>
                  <th class="pb-3 font-semibold">Alunos</th>
                  <th class="pb-3 font-semibold">Diretor de Turma</th>
                  <th class="pb-3 text-right font-semibold">Ação</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-100 text-slate-700 font-medium">
                <tr v-for="c in classrooms" :key="c.id" class="hover:bg-slate-50/80 transition-colors">
                  <td class="py-3.5 font-bold text-slate-800 flex items-center gap-2">
                    <span class="w-2 h-2 rounded-full bg-indigo-500"></span>
                    {{ c.name }}
                  </td>
                  <td class="py-3.5 text-slate-600">{{ c.grade_level_name }}</td>
                  <td class="py-3.5">
                    <span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-100 text-slate-700">
                      {{ c.shift }}
                    </span>
                  </td>
                  <td class="py-3.5 font-bold text-slate-800">{{ c.total_students }} / {{ c.capacity }}</td>
                  <td class="py-3.5 text-slate-600">{{ c.head_teacher_name || 'Não atribuído' }}</td>
                  <td class="py-3.5 text-right">
                    <router-link
                      :to="`/notas?classroom=${c.id}`"
                      class="text-indigo-600 hover:text-indigo-800 font-bold hover:underline"
                    >
                      Pauta
                    </router-link>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- Sample Mini-Pauta Snapshot -->
        <div class="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
          <div class="flex items-center justify-between mb-4">
            <div>
              <h2 class="text-base font-extrabold text-slate-800">Destaques Académicos • 10ª Classe (Matemática)</h2>
              <p class="text-xs text-slate-400">Médias parciais de avaliação contínua e prova</p>
            </div>
            <router-link to="/notas" class="text-xs font-bold text-indigo-600 hover:text-indigo-800">
              Lançar mais notas &rarr;
            </router-link>
          </div>

          <div class="space-y-3">
            <div v-for="aluno in topStudents" :key="aluno.name" class="flex items-center justify-between p-3 rounded-2xl bg-slate-50 border border-slate-100">
              <div class="flex items-center gap-3">
                <div class="w-8 h-8 rounded-full bg-indigo-100 text-indigo-700 font-extrabold text-xs flex items-center justify-center">
                  {{ aluno.name[0] }}
                </div>
                <div>
                  <p class="text-xs font-bold text-slate-800">{{ aluno.name }}</p>
                  <p class="text-[11px] text-slate-400">Processo: {{ aluno.num }}</p>
                </div>
              </div>
              <div class="flex items-center gap-4">
                <div class="text-right">
                  <span class="text-xs font-extrabold text-emerald-600">{{ aluno.media }} / 20</span>
                  <p class="text-[10px] text-slate-400">Média 1º Trimestre</p>
                </div>
                <span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                  Aprovado
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Right 1 Col: Recent Payments and Announcements -->
      <div class="space-y-6">
        <!-- Recent Payments Box -->
        <div class="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
          <div class="flex items-center justify-between mb-4">
            <h2 class="text-base font-extrabold text-slate-800">Recebimentos Recentes</h2>
            <router-link to="/financeiro" class="text-xs font-bold text-indigo-600 hover:text-indigo-800">
              Ver Todos
            </router-link>
          </div>

          <div class="space-y-3">
            <div v-for="pay in recentPayments" :key="pay.id" class="p-3 rounded-2xl bg-slate-50 border border-slate-100 flex items-center justify-between">
              <div>
                <p class="text-xs font-bold text-slate-800">{{ pay.student_name }}</p>
                <p class="text-[10px] text-slate-400">{{ pay.method }} • {{ pay.ref }}</p>
              </div>
              <div class="text-right">
                <p class="text-xs font-black text-emerald-600">+ {{ formatCurrency(pay.amount) }}</p>
                <span class="text-[10px] text-slate-400">{{ pay.date }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Announcements Box -->
        <div class="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
          <div class="flex items-center justify-between mb-4">
            <h2 class="text-base font-extrabold text-slate-800">Mural da Escola</h2>
            <router-link to="/comunicados" class="text-xs font-bold text-indigo-600 hover:text-indigo-800">
              Mural
            </router-link>
          </div>

          <div class="space-y-3">
            <div class="p-3.5 rounded-2xl bg-indigo-50/60 border border-indigo-100">
              <span class="px-2 py-0.5 rounded-full text-[9px] font-black uppercase bg-indigo-600 text-white">
                Circular
              </span>
              <h3 class="text-xs font-bold text-slate-800 mt-1.5">Calendário das Provas do 1º Trimestre</h3>
              <p class="text-[11px] text-slate-600 mt-1 line-clamp-2">
                As provas do 1º trimestre iniciam no próximo dia 20 de Abril. Todos os professores devem submeter as minipautas até dia 15.
              </p>
            </div>

            <div class="p-3.5 rounded-2xl bg-slate-50 border border-slate-100">
              <span class="px-2 py-0.5 rounded-full text-[9px] font-black uppercase bg-slate-200 text-slate-700">
                Aviso Geral
              </span>
              <h3 class="text-xs font-bold text-slate-800 mt-1.5">Reunião Geral com Encarregados de Educação</h3>
              <p class="text-[11px] text-slate-600 mt-1 line-clamp-2">
                Sábado às 09:30 no anfiteatro central. Pauta: Desempenho escolar e renovação de matrículas.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useTenantStore } from '@/stores/tenant'
import apiClient from '@/api/client'
import StatCard from '@/components/common/StatCard.vue'
import {
  GraduationCap,
  Users,
  CreditCard,
  CheckCircle2,
  UserPlus,
  Award,
  Receipt,
  CalendarDays,
  FileBadge
} from 'lucide-vue-next'

const authStore = useAuthStore()
const tenantStore = useTenantStore()

const stats = ref({
  totalStudents: 5,
  totalClassrooms: 2,
  totalPaid: 140000.0,
})

const classrooms = ref([])

const topStudents = [
  { name: 'Beatriz Rosa Domingos', num: '2026002', media: '18.2' },
  { name: 'Lucas Gabriel Baptista', num: '2026001', media: '15.2' },
  { name: 'Daniela Luísa Miguel', num: '2026004', media: '14.2' },
]

const recentPayments = [
  { id: 1, student_name: 'Lucas Gabriel Baptista', method: 'Multicaixa Express', ref: 'MCX-2026001-FEV', amount: 28000.0, date: '10 Fev' },
  { id: 2, student_name: 'Beatriz Rosa Domingos', method: 'Multicaixa Express', ref: 'MCX-2026002-FEV', amount: 28000.0, date: '10 Fev' },
  { id: 3, student_name: 'Carlos Eduardo dos Santos', method: 'Transferência', ref: 'TRF-98213', amount: 28000.0, date: '11 Fev' },
]

onMounted(async () => {
  try {
    const [resClasses, resStudents, resMetrics] = await Promise.allSettled([
      apiClient.get('/api/academic/classrooms/'),
      apiClient.get('/api/academic/students/'),
      apiClient.get('/api/finance/invoices/metrics/')
    ])

    if (resClasses.status === 'fulfilled') {
      classrooms.value = resClasses.value.data
      stats.value.totalClassrooms = resClasses.value.data.length
    }
    if (resStudents.status === 'fulfilled') {
      stats.value.totalStudents = resStudents.value.data.length
    }
    if (resMetrics.status === 'fulfilled') {
      stats.value.totalPaid = resMetrics.value.data.total_paid
    }
  } catch (err) {
    console.error('Error fetching dashboard data', err)
  }
})

function formatCurrency(val) {
  const currency = tenantStore.currentSchool?.currency || 'Kz'
  const formatted = new Intl.NumberFormat('pt-AO', {
    maximumFractionDigits: 0
  }).format(val || 0)
  return `${formatted} ${currency}`
}
</script>
