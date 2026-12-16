<template>
  <div class="space-y-6">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <BookMarked class="w-7 h-7 text-indigo-600" />
          Biblioteca Escolar & Empréstimos
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Registo de acervo de livros didáticos, controlo de cópias disponíveis e empréstimos a alunos.
        </p>
      </div>

      <div class="flex items-center gap-2">
        <button
          @click="showAddBookModal = true"
          class="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <Plus class="w-4 h-4" />
          Registar Novo Livro
        </button>
      </div>
    </div>

    <!-- Books List Table -->
    <div class="bg-white rounded-3xl shadow-sm border border-slate-100 overflow-hidden">
      <div class="p-4 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
        <span class="text-xs font-bold text-slate-700">{{ books.length }} Obras no Acervo</span>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs">
          <thead>
            <tr class="bg-slate-50 border-b border-slate-100 text-slate-400 uppercase font-semibold">
              <th class="py-3 px-5">Título da Obra</th>
              <th class="py-3 px-5">Autor</th>
              <th class="py-3 px-5">Categoria</th>
              <th class="py-3 px-5">Localização / Estante</th>
              <th class="py-3 px-5 text-center">Exemplares</th>
              <th class="py-3 px-5 text-right">Estado</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 font-medium">
            <tr v-for="b in books" :key="b.id" class="hover:bg-slate-50/60">
              <td class="py-3 px-5 font-bold text-slate-900">
                {{ b.title }}
                <span v-if="b.isbn" class="block text-[10px] text-slate-400 font-mono">ISBN: {{ b.isbn }}</span>
              </td>
              <td class="py-3 px-5 text-slate-700">{{ b.author }}</td>
              <td class="py-3 px-5 text-slate-600">{{ b.category_name || 'Geral' }}</td>
              <td class="py-3 px-5 font-mono text-[11px] text-slate-500">{{ b.shelf_location || 'Estante Central' }}</td>
              <td class="py-3 px-5 text-center font-mono font-bold">
                <span class="text-emerald-600">{{ b.available_copies }}</span> / {{ b.total_copies }}
              </td>
              <td class="py-3 px-5 text-right">
                <span
                  class="px-2.5 py-1 rounded-full text-[10px] font-extrabold uppercase"
                  :class="b.available_copies > 0 ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-700'"
                >
                  {{ b.available_copies > 0 ? 'Disponível' : 'Esgotado' }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import apiClient from '@/api/client'
import { BookMarked, Plus } from 'lucide-vue-next'

const books = ref([])
const showAddBookModal = ref(false)

onMounted(async () => {
  try {
    const res = await apiClient.get('/api/library/books/')
    books.value = res.data
  } catch (err) {
    console.error('Error loading books', err)
  }
})
</script>
