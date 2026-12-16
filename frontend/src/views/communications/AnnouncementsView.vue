<template>
  <div class="space-y-6">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <Bell class="w-7 h-7 text-indigo-600" />
          Mural de Avisos & Ocorrências
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Circulares da direção, avisos para professores e alunos, e registo de disciplina escolar.
        </p>
      </div>

      <button
        v-if="authStore.isAdmin"
        @click="showCreateModal = true"
        class="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2 self-start"
      >
        <Plus class="w-4 h-4" />
        Publicar Novo Comunicado
      </button>
    </div>

    <!-- Announcements Cards Grid -->
    <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <div
        v-for="ann in announcements"
        :key="ann.id"
        class="bg-white rounded-3xl p-6 shadow-sm border border-slate-100 flex flex-col justify-between hover:shadow-md transition-shadow relative overflow-hidden"
      >
        <div v-if="ann.is_urgent" class="absolute top-0 right-0 left-0 h-1.5 bg-rose-500"></div>

        <div>
          <div class="flex items-center justify-between gap-2">
            <span
              class="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase"
              :class="ann.is_urgent ? 'bg-rose-50 text-rose-700 border border-rose-200' : 'bg-indigo-50 text-indigo-700 border border-indigo-200'"
            >
              {{ ann.is_urgent ? 'Urgente / Importante' : 'Circular Oficial' }}
            </span>
            <span class="text-[11px] font-mono text-slate-400">
              {{ ann.published_at ? new Date(ann.published_at).toLocaleDateString() : 'Hoje' }}
            </span>
          </div>

          <h2 class="text-base font-extrabold text-slate-900 mt-3">{{ ann.title }}</h2>
          <p class="text-xs text-slate-600 mt-2 leading-relaxed whitespace-pre-line">{{ ann.content }}</p>
        </div>

        <div class="mt-6 pt-4 border-t border-slate-100 flex items-center justify-between text-xs text-slate-400">
          <span>Destinatários: <strong class="text-slate-700">{{ ann.target_role }}</strong></span>
          <span>Por: <strong class="text-slate-700">{{ ann.author_name || 'Direção' }}</strong></span>
        </div>
      </div>
    </div>

    <!-- Modal: Publicar Comunicado -->
    <Modal v-model="showCreateModal" title="Publicar Comunicado ou Circular">
      <form @submit.prevent="handleCreateAnnouncement" class="space-y-4">
        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Título do Comunicado</label>
          <input
            v-model="newAnn.title"
            type="text"
            required
            placeholder="Ex: Calendário das Provas Trimestrais"
            class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-bold"
          />
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Destinatários</label>
            <select
              v-model="newAnn.target_role"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold"
            >
              <option value="ALL">Toda a Comunidade Escolar</option>
              <option value="TEACHER">Apenas Professores</option>
              <option value="STUDENT">Apenas Alunos e Encarregados</option>
            </select>
          </div>
          <div class="flex items-center pt-5">
            <label class="flex items-center gap-2 cursor-pointer text-xs font-bold text-slate-700">
              <input type="checkbox" v-model="newAnn.is_urgent" class="rounded text-indigo-600 focus:ring-indigo-500" />
              Destacar como Urgente
            </label>
          </div>
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Conteúdo da Mensagem</label>
          <textarea
            v-model="newAnn.content"
            required
            rows="4"
            placeholder="Escreva aqui a circular ou aviso..."
            class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:ring-2 focus:ring-indigo-500 font-medium"
          ></textarea>
        </div>

        <div class="pt-4 flex items-center justify-end gap-3 border-t border-slate-100">
          <button
            type="button"
            @click="showCreateModal = false"
            class="px-4 py-2 border border-slate-200 text-slate-600 font-bold text-xs rounded-xl"
          >
            Cancelar
          </button>
          <button
            type="submit"
            class="px-5 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all"
          >
            Publicar no Mural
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
import { Bell, Plus } from 'lucide-vue-next'

const authStore = useAuthStore()
const announcements = ref([])
const showCreateModal = ref(false)

const newAnn = ref({
  title: '',
  content: '',
  target_role: 'ALL',
  is_urgent: false,
})

onMounted(async () => {
  await loadAnnouncements()
})

async function loadAnnouncements() {
  try {
    const res = await apiClient.get('/api/communications/announcements/')
    announcements.value = res.data
    if (res.data.length === 0) {
      // Seed default sample announcements for display
      announcements.value = [
        {
          id: 1,
          title: 'Calendário das Avaliações do 1º Trimestre',
          content: 'Informamos a toda a comunidade escolar que o período de provas decorrerá entre 20 e 30 do corrente mês. As minipautas provisórias serão afixadas até dia 15.',
          target_role: 'ALL',
          is_urgent: true,
          published_at: new Date().toISOString(),
          author_name: 'Direção Pedagógica'
        },
        {
          id: 2,
          title: 'Entrega dos Planos de Aula Quinzenais',
          content: 'Recordamos aos senhores docentes a obrigatoriedade da entrega dos planos de aula quinzenais na coordenação pedagógica todas as sextas-feiras.',
          target_role: 'TEACHER',
          is_urgent: false,
          published_at: new Date().toISOString(),
          author_name: 'Coordenação'
        }
      ]
    }
  } catch (err) {
    console.error('Error loading announcements', err)
  }
}

async function handleCreateAnnouncement() {
  try {
    await apiClient.post('/api/communications/announcements/', newAnn.value)
    showCreateModal.value = false
    newAnn.value = { title: '', content: '', target_role: 'ALL', is_urgent: false }
    await loadAnnouncements()
  } catch (err) {
    alert('Erro ao publicar: ' + err.message)
  }
}
</script>
