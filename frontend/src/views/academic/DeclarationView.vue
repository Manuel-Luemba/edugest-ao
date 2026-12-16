<template>
  <div class="space-y-6 max-w-4xl mx-auto">
    <!-- Top Action Toolbar (Hidden in Print) -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 print:hidden bg-white p-5 rounded-2xl shadow-sm border border-slate-100">
      <div>
        <h1 class="text-xl font-black text-slate-800 tracking-tight flex items-center gap-2">
          <FileBadge class="w-6 h-6 text-indigo-600" />
          Declaração com QR Code de Validação
        </h1>
        <p class="text-xs text-slate-500 mt-0.5">
          Emissão oficial protocolar conforme as diretrizes do Ministério da Educação de Angola (MED).
        </p>
      </div>

      <div class="flex flex-wrap items-center gap-3">
        <!-- Student selection -->
        <select
          v-model="selectedStudentId"
          @change="onStudentChange"
          class="px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold text-slate-800"
        >
          <option v-for="s in students" :key="s.id" :value="s.id">
            {{ s.full_name }} (Proc: {{ s.student_number }})
          </option>
        </select>

        <!-- Purpose selection -->
        <input
          v-model="documentPurpose"
          type="text"
          placeholder="Finalidade (ex: Fins de BI / Passaporte)"
          class="px-3 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-medium w-48"
        />

        <button
          @click="generateAndPrint"
          class="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <Printer class="w-4 h-4" />
          Imprimir Declaração A4
        </button>
      </div>
    </div>

    <!-- Official Printable Document Page (A4 Format) -->
    <div
      class="bg-white rounded-3xl p-10 sm:p-14 shadow-sm border border-slate-200 print:shadow-none print:border-none print:p-0 relative font-serif text-slate-900 leading-relaxed"
      style="min-height: 297mm;"
    >
      <!-- Republic of Angola & MED Official Letterhead -->
      <div class="text-center pb-6 border-b border-slate-900 space-y-1">
        <!-- National Emblem Silhouette / Star -->
        <div class="w-12 h-12 mx-auto rounded-full bg-slate-900 text-amber-400 flex items-center justify-center font-black text-xl mb-2 shadow-sm">
          ★
        </div>
        <h2 class="text-xs font-bold tracking-widest uppercase text-slate-700">
          República de Angola
        </h2>
        <h3 class="text-sm font-extrabold tracking-wider uppercase text-slate-800">
          Governo Provincial de Luanda • Ministério da Educação
        </h3>
        <h1 class="text-xl sm:text-2xl font-black tracking-tight uppercase text-slate-900 pt-1 font-sans">
          {{ tenantStore.currentSchool?.name || 'Colégio Esperança Internacional' }}
        </h1>
        <p class="text-[11px] font-sans text-slate-500 font-medium">
          Ensino Primário e Secundário • Alvará de Funcionamento nº 412/MED/GPL
        </p>
        <p class="text-[10px] font-sans text-slate-400">
          {{ tenantStore.currentSchool?.address || 'Av. 21 de Janeiro, Luanda' }} • Contacto: {{ tenantStore.currentSchool?.phone || '+244 923 000 111' }}
        </p>
      </div>

      <!-- Title -->
      <div class="text-center my-10">
        <h2 class="text-lg sm:text-xl font-black uppercase tracking-widest text-slate-900 underline underline-offset-8 decoration-2">
          Declaração de Matrícula e Frequência
        </h2>
        <p class="text-xs font-sans font-bold text-indigo-900 mt-2">
          Processo de Registo Oficial nº {{ activeStudent?.student_number || '2026001' }}/{{ activeYear?.name || '2026' }}
        </p>
      </div>

      <!-- Canonical Body Text (MED Angola standard legal form) -->
      <div class="space-y-6 text-sm text-justify leading-loose font-serif">
        <p class="indent-8">
          A Direção do <strong>{{ tenantStore.currentSchool?.name || 'Colégio Esperança Internacional' }}</strong>, no uso das faculdades que por Lei, Estatuto e Regulamentos do Ministério da Educação da República de Angola lhe são conferidas, declara para os devidos efeitos legais e administrativos que:
        </p>

        <div class="p-6 bg-slate-50/80 rounded-2xl border border-slate-200/80 my-4 space-y-2 font-sans text-xs">
          <p>
            <span class="text-slate-500 font-semibold uppercase text-[10px] block">Nome do Aluno:</span>
            <strong class="text-base text-slate-900 font-black">{{ activeStudent?.full_name || 'Lucas Gabriel Baptista' }}</strong>
          </p>
          <div class="grid grid-cols-2 sm:grid-cols-3 gap-3 pt-2 border-t border-slate-200 text-slate-700">
            <div>
              <span class="text-slate-400 text-[10px] block uppercase font-bold">Filho(a) de:</span>
              <strong>{{ activeStudent?.parent_name || 'Adão Baptista' }}</strong>
            </div>
            <div>
              <span class="text-slate-400 text-[10px] block uppercase font-bold">Naturalidade:</span>
              <strong>{{ activeStudent?.naturalidade || 'Luanda' }}</strong>
            </div>
            <div>
              <span class="text-slate-400 text-[10px] block uppercase font-bold">Documento (B.I.):</span>
              <strong class="font-mono">{{ activeStudent?.bi_number || '002918230LA045' }}</strong>
            </div>
          </div>
        </div>

        <p class="indent-8">
          Encontra-se devidamente matriculado(a) e a frequentar regularmente as atividades letivas nesta instituição de ensino no <strong>Ano Letivo de {{ activeYear?.name || '2026/2027' }}</strong>, na <strong>{{ activeStudent?.current_classroom?.grade_level || '10ª Classe' }}</strong>, Turma <strong>{{ activeStudent?.current_classroom?.name || 'Turma A' }}</strong>, sob o Número de Processo Individual <strong>{{ activeStudent?.student_number || '2026001' }}</strong>.
        </p>

        <p class="indent-8">
          Por ser verdade e ter sido expressamente solicitada para <strong>{{ documentPurpose }}</strong>, mandou-se lavrar e passar a presente Declaração que vai por mim assinada e devidamente autenticada com o carimbo a óleo e selo digital em uso nesta Direção.
        </p>
      </div>

      <!-- Date & Place -->
      <div class="mt-8 text-right font-serif text-sm">
        <p>
          Luanda, aos {{ currentDateFormatted }}.
        </p>
      </div>

      <!-- Bottom Signature & Digital Verification Block -->
      <div class="mt-14 pt-8 border-t border-slate-200 grid grid-cols-2 gap-8 items-end">
        <!-- Left: QR Code Seal of Authenticity -->
        <div class="flex items-start gap-4 font-sans">
          <div class="p-2 bg-white border border-slate-200 rounded-xl shadow-sm shrink-0">
            <img v-if="qrCodeDataUrl" :src="qrCodeDataUrl" alt="QR Code de Verificação" class="w-24 h-24" />
            <div v-else class="w-24 h-24 bg-slate-100 flex items-center justify-center text-[10px] text-slate-400">
              A gerar QR...
            </div>
          </div>
          <div class="text-[11px] space-y-1">
            <span class="inline-flex items-center gap-1 font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded text-[10px] uppercase">
              ✓ Autenticação Digital MED
            </span>
            <p class="font-mono font-bold text-slate-800 text-xs">{{ documentCode }}</p>
            <p class="text-slate-500 text-[10px] leading-tight">
              Aponte a câmara do telemóvel para validar a autenticidade deste documento no servidor oficial.
            </p>
          </div>
        </div>

        <!-- Right: Stamp & Signature -->
        <div class="text-center font-sans">
          <div class="relative inline-block">
            <!-- Simulated Official Circular Stamp -->
            <div class="absolute -top-10 left-1/2 -translate-x-1/2 w-28 h-28 rounded-full border-2 border-indigo-700/40 text-indigo-800/40 font-mono text-[8px] uppercase flex items-center justify-center text-center p-2 rotate-[-12deg] pointer-events-none">
              ★ GOVERNO DE LUANDA ★ COLÉGIO ESPERANÇA ★ MED
            </div>
            <div class="w-48 border-b-2 border-slate-900 pb-1 mb-2"></div>
          </div>
          <p class="font-black text-slate-900 text-xs uppercase">A Direção Geral</p>
          <p class="text-[11px] text-slate-500 font-medium">Manuel Diretor</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useTenantStore } from '@/stores/tenant'
import apiClient from '@/api/client'
import QRCode from 'qrcode'
import { FileBadge, Printer } from 'lucide-vue-next'

const route = useRoute()
const tenantStore = useTenantStore()

const students = ref([])
const selectedStudentId = ref(null)
const activeYear = ref(null)
const documentPurpose = ref('Efeitos de Bilhete de Identidade e Passaporte')
const documentCode = ref('MED-AO-2026-X8849')
const qrCodeDataUrl = ref('')

const activeStudent = computed(() => {
  return students.value.find(s => s.id === selectedStudentId.value)
})

const currentDateFormatted = computed(() => {
  const d = new Date()
  const months = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']
  return `${d.getDate()} de ${months[d.getMonth()]} de ${d.getFullYear()}`
})

onMounted(async () => {
  try {
    const [resStudents, resYear] = await Promise.all([
      apiClient.get('/api/academic/students/'),
      apiClient.get('/api/academic/academic-years/current/')
    ])
    students.value = resStudents.data
    activeYear.value = resYear.data

    const queryStudent = route.query.student
    if (queryStudent && students.value.some(s => s.id === Number(queryStudent))) {
      selectedStudentId.value = Number(queryStudent)
    } else if (students.value.length > 0) {
      selectedStudentId.value = students.value[0].id
    }

    await syncDocumentRecord()
  } catch (err) {
    console.error('Error loading declaration data', err)
  }
})

async function onStudentChange() {
  await syncDocumentRecord()
}

async function syncDocumentRecord() {
  if (!activeStudent.value || !activeStudent.value.current_classroom) return

  try {
    // Check or create official document record on backend
    const res = await apiClient.post('/api/academic/documents/', {
      student: activeStudent.value.id,
      enrollment: activeStudent.value.current_classroom.id,
      academic_year: activeYear.value?.id || 1,
      document_type: 'DECLARACAO_MATRICULA',
      purpose: documentPurpose.value
    })
    documentCode.value = res.data.document_code
  } catch (err) {
    // If fallback, use format
    documentCode.value = `MED-AO-2026-${activeStudent.value.student_number}`
  }

  // Generate QR Code data URL linking to the public validation page
  const verificationUrl = `${window.location.origin}/verificar/${documentCode.value}`
  try {
    qrCodeDataUrl.value = await QRCode.toDataURL(verificationUrl, {
      width: 200,
      margin: 1,
      color: {
        dark: '#0f172a',
        light: '#ffffff'
      }
    })
  } catch (err) {
    console.error('Error generating QR code', err)
  }
}

function generateAndPrint() {
  window.print()
}
</script>
