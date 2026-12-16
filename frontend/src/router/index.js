import { createRouter, createWebHistory } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import LoginView from '@/views/LoginView.vue'
import DashboardView from '@/views/DashboardView.vue'
import SaasTenantsView from '@/views/SaasTenantsView.vue'
import ClassroomsView from '@/views/academic/ClassroomsView.vue'
import StudentsView from '@/views/academic/StudentsView.vue'
import CurriculumView from '@/views/academic/CurriculumView.vue'
import GradesJournalView from '@/views/evaluations/GradesJournalView.vue'
import AttendanceView from '@/views/evaluations/AttendanceView.vue'
import ReportCardView from '@/views/evaluations/ReportCardView.vue'
import InvoicesView from '@/views/finance/InvoicesView.vue'
import AnnouncementsView from '@/views/communications/AnnouncementsView.vue'
import TimetableView from '@/views/academic/TimetableView.vue'
import StudentCardsView from '@/views/academic/StudentCardsView.vue'
import PautaGeralView from '@/views/evaluations/PautaGeralView.vue'
import DeclarationView from '@/views/academic/DeclarationView.vue'
import VerifyDocumentView from '@/views/VerifyDocumentView.vue'
import AuditLogsView from '@/views/admin/AuditLogsView.vue'
import TransportView from '@/views/transport/TransportView.vue'
import LibraryView from '@/views/library/LibraryView.vue'
import AdmissionsView from '@/views/admissions/AdmissionsView.vue'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: LoginView,
  },
  {
    path: '/verificar/:code?',
    name: 'verify-document',
    component: VerifyDocumentView,
    meta: { public: true }
  },
  {
    path: '/',
    component: AppLayout,
    children: [
      {
        path: '',
        name: 'dashboard',
        component: DashboardView,
      },
      {
        path: 'saas',
        name: 'saas-tenants',
        component: SaasTenantsView,
      },
      {
        path: 'turmas',
        name: 'classrooms',
        component: ClassroomsView,
      },
      {
        path: 'alunos',
        name: 'students',
        component: StudentsView,
      },
      {
        path: 'cartoes',
        name: 'student-cards',
        component: StudentCardsView,
      },
      {
        path: 'horarios',
        name: 'timetables',
        component: TimetableView,
      },
      {
        path: 'curriculo',
        name: 'curriculum',
        component: CurriculumView,
      },
      {
        path: 'declaracao',
        name: 'declaration',
        component: DeclarationView,
      },
      {
        path: 'notas',
        name: 'grades',
        component: GradesJournalView,
      },
      {
        path: 'pauta-geral',
        name: 'pauta-geral',
        component: PautaGeralView,
      },
      {
        path: 'presencas',
        name: 'attendance',
        component: AttendanceView,
      },
      {
        path: 'boletim',
        name: 'report-card',
        component: ReportCardView,
      },
      {
        path: 'financeiro',
        name: 'finance',
        component: InvoicesView,
      },
      {
        path: 'comunicados',
        name: 'announcements',
        component: AnnouncementsView,
      },
      {
        path: 'transporte',
        name: 'transport',
        component: TransportView,
      },
      {
        path: 'biblioteca',
        name: 'library',
        component: LibraryView,
      },
      {
        path: 'candidaturas',
        name: 'admissions',
        component: AdmissionsView,
      },
      {
        path: 'auditoria',
        name: 'audit-logs',
        component: AuditLogsView,
      },
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('edugest_token')
  if (to.meta.public || to.name === 'login') {
    next()
  } else if (!token) {
    next({ name: 'login' })
  } else {
    next()
  }
})


export default router
