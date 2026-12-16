<template>
  <div class="min-h-screen bg-slate-900 text-slate-800 flex items-center justify-center p-4 sm:p-6 selection:bg-indigo-500 selection:text-white">
    <div class="max-w-xl w-full bg-white rounded-3xl shadow-2xl p-6 sm:p-8 border border-slate-100 space-y-6">
      <!-- Loading State -->
      <div v-if="loading" class="text-center py-12 space-y-3">
        <div class="w-10 h-10 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto"></div>
        <p class="text-xs font-bold text-slate-600">A verificar autenticidade do documento no servidor oficial...</p>
      </div>

      <!-- Valid Document Result -->
      <div v-else-if="result && result.is_valid" class="space-y-6">
        <!-- Official Banner -->
        <div class="p-4 bg-emerald-50 border border-emerald-200 rounded-2xl flex items-center gap-3">
          <div class="w-12 h-12 rounded-xl bg-emerald-600 text-white flex items-center justify-center shrink-0 shadow-md shadow-emerald-600/30">
            <ShieldCheck class="w-7 h-7" />
          </div>
          <div>
            <span class="text-[10px] font-black uppercase tracking-wider text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded">
              Selo de Autenticidade Digital
            </span>
            <h1 class="text-base font-extrabold text-emerald-950 mt-1">
              Documento Autêntico e Válido
            </h1>
            <p class="text-[11px] text-emerald-800">
              Emitido oficialmente e registado na base de dados do Ministério da Educação.
            </p>
          </div>
        </div>

        <!-- Document Details Card -->
        <div class="space-y-3 text-xs bg-slate-50 p-5 rounded-2xl border border-slate-200">
          <div class="flex items-center justify-between pb-3 border-b border-slate-200">
            <span class="text-slate-500 font-bold uppercase text-[10px]">Código Digital:</span>
            <span class="font-mono font-black text-indigo-700 text-sm">{{ result.document_code }}</span>
          </div>

          <div class="flex items-center justify-between">
            <span class="text-slate-500">Instituição Emissora:</span>
            <span class="font-bold text-slate-900">{{ result.school_name }}</span>
          </div>

          <div class="flex items-center justify-between">
            <span class="text-slate-500">Tipo de Documento:</span>
            <span class="font-bold text-slate-900">{{ result.document_type_display }}</span>
          </div>

          <div class="flex items-center justify-between">
            <span class="text-slate-500">Nome do Estudante:</span>
            <strong class="font-black text-slate-900 text-sm">{{ result.student_name }}</strong>
          </div>

          <div class="flex items-center justify-between">
            <span class="text-slate-500">Nº de Processo / Matrícula:</span>
            <span class="font-mono font-bold text-slate-900">{{ result.student_number }}</span>
          </div>

          <div class="flex items-center justify-between">
            <span class="text-slate-500">Bilhete de Identidade:</span>
            <span class="font-mono font-bold text-slate-900">{{ result.bi_number }}</span>
          </div>

          <div class="flex items-center justify-between">
            <span class="text-slate-500">Classe / Turma:</span>
            <span class="font-bold text-slate-900">{{ result.grade_level }} • {{ result.classroom_name }}</span>
          </div>

          <div class="flex items-center justify-between">
            <span class="text-slate-500">Ano Letivo:</span>
            <span class="font-bold text-slate-900">{{ result.academic_year }}</span>
          </div>

          <div class="flex items-center justify-between">
            <span class="text-slate-500">Data de Emissão:</span>
            <span class="font-bold text-slate-900">{{ result.issue_date }}</span>
          </div>

          <div class="flex items-center justify-between pt-2 border-t border-slate-200">
            <span class="text-slate-500">Finalidade Declarada:</span>
            <span class="font-bold text-indigo-700">{{ result.purpose }}</span>
          </div>
        </div>

        <p class="text-[11px] text-slate-400 text-center leading-relaxed">
          Esta consulta valida que a folha física corresponde integralmente ao registo oficial nos servidores da instituição escolar.
        </p>
      </div>

      <!-- Invalid Document State -->
      <div v-else class="space-y-4 text-center py-6">
        <div class="w-14 h-14 rounded-2xl bg-rose-50 text-rose-600 flex items-center justify-center mx-auto border border-rose-200">
          <AlertOctagon class="w-8 h-8" />
        </div>
        <h2 class="text-lg font-black text-rose-900">Documento Não Localizado ou Inválido</h2>
        <p class="text-xs text-slate-500 max-w-sm mx-auto">
          O código informado não corresponde a nenhum documento oficial ativo emitido por esta instituição de ensino. Verifique se o código foi digitado corretamente.
        </p>
      </div>

      <!-- Footer back link -->
      <div class="pt-4 border-t border-slate-100 flex items-center justify-between text-xs font-bold text-slate-500">
        <span>EduGest SaaS • Portal de Validação Digital</span>
        <router-link to="/" class="text-indigo-600 hover:text-indigo-800">
          Página Inicial &rarr;
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import apiClient from '@/api/client'
import { ShieldCheck, AlertOctagon } from 'lucide-vue-next'

const route = useRoute()
const loading = ref(true)
const result = ref(null)

onMounted(async () => {
  const code = route.params.code || route.query.code
  if (!code) {
    loading.value = false
    return
  }

  try {
    const res = await apiClient.get('/api/academic/documents/verify/', {
      params: { code }
    })
    result.value = res.data
  } catch (err) {
    result.value = null
  } finally {
    loading.value = false
  }
})
</script>
