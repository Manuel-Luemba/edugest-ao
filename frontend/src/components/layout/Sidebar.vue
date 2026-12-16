<template>
  <aside class="w-64 bg-slate-900 text-slate-300 flex flex-col shrink-0 min-h-screen border-r border-slate-800 selection:bg-indigo-600">
    <!-- Brand Logo -->
    <div class="h-16 flex items-center gap-3 px-6 border-b border-slate-800">
      <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center text-white shadow-lg shadow-indigo-500/30">
        <GraduationCap class="w-5 h-5" />
      </div>
      <div>
        <h1 class="text-base font-extrabold text-white tracking-tight leading-none">EduGest</h1>
        <p class="text-[10px] text-indigo-400 font-semibold tracking-wider uppercase mt-0.5">SaaS Multitenant</p>
      </div>
    </div>

    <!-- Navigation links -->
    <nav class="flex-1 px-4 py-6 space-y-1 overflow-y-auto">
      <div class="px-3 pb-2 text-[10px] font-bold text-slate-400 uppercase tracking-widest">
        Navegação Principal
      </div>

      <!-- SaaS Superadmin Item -->
      <router-link
        v-if="authStore.isAdmin || authStore.isSuperAdmin"
        to="/saas"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/saas' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <Building2 class="w-4 h-4 text-indigo-400 group-hover:text-white" />
        <span>SaaS & Escolas</span>
        <span class="ml-auto text-[10px] bg-indigo-500/30 text-indigo-300 px-1.5 py-0.5 rounded">Multi</span>
      </router-link>

      <!-- Dashboard -->
      <router-link
        v-if="!authStore.isStudent"
        to="/"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <LayoutDashboard class="w-4 h-4 text-slate-400 group-hover:text-white" />
        <span>Painel Principal</span>
      </router-link>

      <!-- Academic Section Header -->
      <div v-if="authStore.isAdmin || authStore.isTeacher" class="pt-4 px-3 pb-2 text-[10px] font-bold text-slate-400 uppercase tracking-widest">
        Académico & Turmas
      </div>

      <!-- Turmas -->
      <router-link
        v-if="authStore.isAdmin || authStore.isTeacher"
        to="/turmas"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/turmas' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <Users class="w-4 h-4 text-slate-400 group-hover:text-white" />
        <span>Turmas & Salas</span>
      </router-link>

      <!-- Alunos e Matrículas -->
      <router-link
        v-if="authStore.isAdmin"
        to="/alunos"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/alunos' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <UserCheck class="w-4 h-4 text-slate-400 group-hover:text-white" />
        <span>Alunos & Matrículas</span>
      </router-link>

      <!-- Cartões de Estudante -->
      <router-link
        v-if="authStore.isAdmin && tenantStore.isModuleEnabled('student_cards')"
        to="/cartoes"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/cartoes' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <Contact class="w-4 h-4 text-indigo-400 group-hover:text-white" />
        <span>Cartões de Estudante</span>
      </router-link>

      <!-- Horários de Aulas -->
      <router-link
        v-if="tenantStore.isModuleEnabled('timetables')"
        to="/horarios"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/horarios' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <CalendarDays class="w-4 h-4 text-slate-400 group-hover:text-white" />
        <span>Horários Escolares</span>
      </router-link>

      <!-- Declarações Oficiais com QR Code -->
      <router-link
        v-if="(authStore.isAdmin || authStore.isStudent) && tenantStore.isModuleEnabled('documents_qr')"
        to="/declaracao"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/declaracao' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <FileBadge class="w-4 h-4 text-amber-400 group-hover:text-white" />
        <span>Declarações & QR Code</span>
      </router-link>

      <!-- Matriz Curricular -->
      <router-link
        v-if="authStore.isAdmin"
        to="/curriculo"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/curriculo' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <BookOpen class="w-4 h-4 text-slate-400 group-hover:text-white" />
        <span>Cursos & Disciplinas</span>
      </router-link>

      <!-- Pedagogical & Evaluations Section -->
      <div v-if="tenantStore.isModuleEnabled('evaluations')" class="pt-4 px-3 pb-2 text-[10px] font-bold text-slate-400 uppercase tracking-widest">
        Avaliações & Notas (MED)
      </div>

      <!-- Lançamento de Notas / Minipautas -->
      <router-link
        v-if="(authStore.isAdmin || authStore.isTeacher) && tenantStore.isModuleEnabled('evaluations')"
        to="/notas"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/notas' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <Award class="w-4 h-4 text-slate-400 group-hover:text-white" />
        <span>Notas & Minipautas</span>
      </router-link>

      <!-- Pauta Geral (Conselho de Turma) -->
      <router-link
        v-if="(authStore.isAdmin || authStore.isTeacher) && tenantStore.isModuleEnabled('evaluations')"
        to="/pauta-geral"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/pauta-geral' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <Table2 class="w-4 h-4 text-violet-400 group-hover:text-white" />
        <span>Pauta Geral da Turma</span>
      </router-link>

      <!-- Diário de Presenças / Faltas -->
      <router-link
        v-if="(authStore.isAdmin || authStore.isTeacher) && tenantStore.isModuleEnabled('attendance')"
        to="/presencas"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/presencas' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <CalendarCheck class="w-4 h-4 text-slate-400 group-hover:text-white" />
        <span>Diário de Presenças</span>
      </router-link>

      <!-- Boletim Escolar (Student & Admin) -->
      <router-link
        v-if="tenantStore.isModuleEnabled('evaluations')"
        to="/boletim"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/boletim' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <FileText class="w-4 h-4 text-slate-400 group-hover:text-white" />
        <span>Boletim Escolar</span>
      </router-link>

      <!-- Finance Section -->
      <div v-if="tenantStore.isModuleEnabled('finance')" class="pt-4 px-3 pb-2 text-[10px] font-bold text-slate-400 uppercase tracking-widest">
        Financeiro & Secretária
      </div>

      <!-- Propinas e Faturas -->
      <router-link
        v-if="tenantStore.isModuleEnabled('finance')"
        to="/financeiro"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/financeiro' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <CreditCard class="w-4 h-4 text-slate-400 group-hover:text-white" />
        <span>Propinas & Recibos</span>
      </router-link>

      <!-- Avisos e Ocorrências -->
      <router-link
        v-if="tenantStore.isModuleEnabled('announcements')"
        to="/comunicados"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/comunicados' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <Bell class="w-4 h-4 text-slate-400 group-hover:text-white" />
        <span>Mural de Avisos</span>
      </router-link>

      <!-- Transporte Escolar -->
      <router-link
        to="/transporte"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/transporte' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <Bus class="w-4 h-4 text-amber-400 group-hover:text-white" />
        <span>Transporte & Carrinhas</span>
        <span class="ml-auto text-[9px] bg-amber-500/20 text-amber-300 font-extrabold px-1.5 py-0.5 rounded">Novo</span>
      </router-link>

      <!-- Biblioteca Escolar -->
      <router-link
        to="/biblioteca"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/biblioteca' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <BookMarked class="w-4 h-4 text-sky-400 group-hover:text-white" />
        <span>Biblioteca Escolar</span>
      </router-link>

      <!-- Candidaturas / Pré-Matrículas Online -->
      <router-link
        v-if="authStore.isAdmin"
        to="/candidaturas"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/candidaturas' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <UserPlus class="w-4 h-4 text-emerald-400 group-hover:text-white" />
        <span>Candidaturas Online</span>
      </router-link>

      <!-- Auditoria & Segurança (Admin only) -->
      <router-link
        v-if="authStore.isAdmin || authStore.isSuperAdmin"
        to="/auditoria"
        class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all group"
        :class="$route.path === '/auditoria' ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30' : 'hover:bg-slate-800 hover:text-white'"
      >
        <ShieldCheck class="w-4 h-4 text-emerald-400 group-hover:text-white" />
        <span>Auditoria & Segurança</span>
      </router-link>
    </nav>

    <!-- Bottom Status Card -->
    <div class="p-4 border-t border-slate-800">
      <div class="bg-slate-800/60 rounded-xl p-3 border border-slate-700/50">
        <div class="flex items-center justify-between text-[11px] font-bold text-slate-300">
          <span>Sistema Ativo</span>
          <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
        </div>
        <p class="text-[10px] text-slate-400 mt-1">PostgreSQL Schema Isolation</p>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth'
import {
  GraduationCap,
  LayoutDashboard,
  Building2,
  Users,
  UserCheck,
  Contact,
  CalendarDays,
  BookOpen,
  Award,
  Table2,
  CalendarCheck,
  FileText,
  FileBadge,
  CreditCard,
  Bell,
  ShieldCheck,
  Bus,
  BookMarked,
  UserPlus
} from 'lucide-vue-next'


const authStore = useAuthStore()
</script>
