<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <Bus class="w-7 h-7 text-indigo-600" />
          Transporte Escolar & Rotas de Carrinha
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Gestão de frota, motoristas, itinerários de recolha e folhas de bordo dos alunos.
        </p>
      </div>

      <div class="flex items-center gap-2">
        <button
          @click="showAddRouteModal = true"
          class="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <Plus class="w-4 h-4" />
          Nova Rota de Transporte
        </button>
      </div>
    </div>

    <!-- 4 KPI Cards -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <StatCard
        title="Rotas Ativas"
        :value="routes.length"
        subtitle="itinerários de transporte"
        variant="indigo"
      >
        <template #icon>
          <MapPin class="w-6 h-6 text-indigo-600" />
        </template>
      </StatCard>

      <StatCard
        title="Frota / Veículos"
        :value="vehicles.length"
        subtitle="carrinhas e autocarros"
        variant="sky"
      >
        <template #icon>
          <Bus class="w-6 h-6 text-sky-600" />
        </template>
      </StatCard>

      <StatCard
        title="Alunos Transportados"
        :value="totalPassengersCount"
        subtitle="subscrições ativas"
        variant="emerald"
      >
        <template #icon>
          <Users class="w-6 h-6 text-emerald-600" />
        </template>
      </StatCard>

      <StatCard
        title="Receita Mensal Transporte"
        :value="formatCurrency(totalMonthlyRevenue)"
        subtitle="faturamento estimado"
        variant="amber"
      >
        <template #icon>
          <DollarSign class="w-6 h-6 text-amber-600" />
        </template>
      </StatCard>
    </div>

    <!-- Routes and Vehicles Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Left 2 Cols: Routes and Stops -->
      <div class="lg:col-span-2 space-y-4">
        <div class="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
          <div class="flex items-center justify-between mb-4">
            <h2 class="text-sm font-black text-slate-800 uppercase tracking-wider">Rotas & Itinerários de Recolha</h2>
            <span class="text-xs text-slate-400 font-bold">{{ routes.length }} cadastradas</span>
          </div>

          <div class="space-y-4">
            <div
              v-for="r in routes"
              :key="r.id"
              class="border border-slate-200/90 rounded-2xl p-5 hover:border-indigo-300 transition-all bg-slate-50/40"
            >
              <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-200">
                <div>
                  <h3 class="text-sm font-black text-slate-900">{{ r.name }}</h3>
                  <p class="text-[11px] text-slate-500 mt-0.5">{{ r.description || 'Sem descrição de trajeto' }}</p>
                </div>
                <div class="flex items-center gap-2">
                  <span class="px-2.5 py-1 bg-indigo-50 text-indigo-700 font-mono font-extrabold text-xs rounded-lg border border-indigo-200">
                    {{ formatCurrency(r.monthly_fee) }}/mês
                  </span>
                  <button
                    @click="viewPassengerManifest(r)"
                    class="px-3 py-1.5 bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs rounded-lg transition-colors flex items-center gap-1.5"
                  >
                    <FileText class="w-3.5 h-3.5" />
                    Folha de Bordo
                  </button>
                </div>
              </div>

              <!-- Driver and Vehicle info -->
              <div class="py-3 grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
                <div>
                  <span class="text-[10px] text-slate-400 font-bold uppercase">Viatura / Matrícula</span>
                  <p class="font-bold text-slate-800 font-mono">{{ r.vehicle_plate || 'Sem viatura' }}</p>
                  <p class="text-[10px] text-slate-500">{{ r.vehicle_model }}</p>
                </div>
                <div>
                  <span class="text-[10px] text-slate-400 font-bold uppercase">Motorista & Contacto</span>
                  <p class="font-bold text-slate-800">{{ r.driver_name || 'A definir' }}</p>
                  <p class="text-[10px] text-indigo-600 font-mono">{{ r.driver_phone }}</p>
                </div>
                <div>
                  <span class="text-[10px] text-slate-400 font-bold uppercase">Ocupação de Lugares</span>
                  <p class="font-bold text-slate-800">{{ r.total_students }} alunos inscritos</p>
                  <p class="text-[10px] text-emerald-600 font-extrabold">Ativa e Regular</p>
                </div>
              </div>

              <!-- Stops List -->
              <div v-if="r.stops && r.stops.length > 0" class="pt-3 border-t border-slate-200">
                <span class="text-[10px] text-slate-400 font-bold uppercase block mb-2">Paragens Principais</span>
                <div class="flex flex-wrap gap-2">
                  <span
                    v-for="s in r.stops"
                    :key="s.id"
                    class="px-2.5 py-1 rounded-lg bg-white border border-slate-200 text-[11px] font-medium text-slate-700 flex items-center gap-1.5"
                  >
                    <Clock class="w-3 h-3 text-indigo-500" />
                    <strong>{{ s.pickup_time.slice(0, 5) }}</strong> - {{ s.name }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Right Column: Vehicles List & Quick Register -->
      <div class="space-y-4">
        <div class="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
          <div class="flex items-center justify-between mb-4">
            <h2 class="text-sm font-black text-slate-800 uppercase tracking-wider">Frota de Carrinhas</h2>
            <button
              @click="showAddVehicleModal = true"
              class="text-xs font-bold text-indigo-600 hover:text-indigo-800"
            >
              + Adicionar
            </button>
          </div>

          <div class="space-y-3">
            <div
              v-for="v in vehicles"
              :key="v.id"
              class="p-3.5 rounded-2xl bg-slate-50 border border-slate-200/80 flex items-center justify-between text-xs"
            >
              <div>
                <p class="font-extrabold text-slate-900 font-mono">{{ v.plate_number }}</p>
                <p class="text-[11px] text-slate-500">{{ v.model_name }}</p>
                <p class="text-[10px] text-slate-400 mt-1">Capacidade: {{ v.capacity }} lugares • Condutor: {{ v.driver_name }}</p>
              </div>
              <span class="w-2.5 h-2.5 rounded-full bg-emerald-500" title="Veículo Operacional"></span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal: Folha de Bordo do Motorista (Lista de Alunos da Rota) -->
    <Modal v-model="showManifestModal" title="Folha de Bordo do Transporte Escolar" size="lg">
      <div v-if="activeManifest" class="space-y-5">
        <div id="manifest-print-area" class="bg-white border-2 border-slate-800 rounded-2xl p-6 text-slate-800">
          <div class="border-b-2 border-slate-900 pb-3 text-center">
            <h3 class="text-base font-black uppercase text-slate-900">{{ activeManifest.route_name }}</h3>
            <p class="text-xs text-slate-500 font-semibold">
              Viatura: {{ activeManifest.vehicle }} • Motorista: {{ activeManifest.driver }}
            </p>
            <div class="mt-2 inline-block px-3 py-0.5 bg-slate-100 rounded-full text-xs font-bold">
              Total de Passageiros: {{ activeManifest.total_passengers }}
            </div>
          </div>

          <div class="py-4">
            <table class="w-full text-left text-xs">
              <thead>
                <tr class="border-b border-slate-200 text-slate-400 text-[10px] uppercase font-bold">
                  <th class="pb-2">Nº</th>
                  <th class="pb-2">Aluno / Processo</th>
                  <th class="pb-2">Paragem de Recolha</th>
                  <th class="pb-2">Hora</th>
                  <th class="pb-2">Contacto Encarregado</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-100 font-medium">
                <tr v-for="(p, i) in activeManifest.passengers" :key="p.id">
                  <td class="py-2.5 font-bold font-mono">{{ i + 1 }}</td>
                  <td class="py-2.5 font-bold text-slate-900">
                    {{ p.student_name }}
                    <span class="block text-[10px] font-mono text-slate-400">Proc: {{ p.student_number }}</span>
                  </td>
                  <td class="py-2.5">{{ p.stop_name || 'Ponto de Encontro Central' }}</td>
                  <td class="py-2.5 font-mono font-bold text-indigo-700">{{ p.pickup_time ? p.pickup_time.slice(0, 5) : '07:00' }}</td>
                  <td class="py-2.5 font-mono text-slate-600">{{ p.parent_phone || p.emergency_contact || '+244 923 000 000' }}</td>
                </tr>
                <tr v-if="activeManifest.passengers.length === 0">
                  <td colspan="5" class="py-4 text-center text-slate-400">Nenhum aluno registado nesta rota.</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="flex items-center justify-end gap-3">
          <button
            @click="showManifestModal = false"
            class="px-4 py-2 border border-slate-200 text-slate-600 font-bold text-xs rounded-xl"
          >
            Fechar
          </button>
          <button
            @click="printManifest"
            class="px-5 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md flex items-center gap-2"
          >
            <Printer class="w-4 h-4" />
            Imprimir Folha de Bordo
          </button>
        </div>
      </div>
    </Modal>

    <!-- Modal: Nova Rota -->
    <Modal v-model="showAddRouteModal" title="Cadastrar Nova Rota de Transporte">
      <form @submit.prevent="saveRoute" class="space-y-4">
        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Nome da Rota</label>
          <input
            v-model="routeForm.name"
            type="text"
            required
            placeholder="Ex: Rota 2 • Zango / Viana / Via Expressa"
            class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold"
          />
        </div>
        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Descrição do Itinerário</label>
          <textarea
            v-model="routeForm.description"
            rows="2"
            placeholder="Principais bairros e avenidas cobertas..."
            class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs"
          ></textarea>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Viatura Designada</label>
            <select
              v-model="routeForm.vehicle"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold"
            >
              <option :value="null">Sem viatura direta</option>
              <option v-for="v in vehicles" :key="v.id" :value="v.id">
                {{ v.plate_number }} ({{ v.model_name }})
              </option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Preço Mensal (Kz)</label>
            <input
              v-model.number="routeForm.monthly_fee"
              type="number"
              required
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold"
            />
          </div>
        </div>
        <div class="pt-4 flex items-center justify-end gap-3 border-t border-slate-100">
          <button
            type="button"
            @click="showAddRouteModal = false"
            class="px-4 py-2 border border-slate-200 text-slate-600 font-bold text-xs rounded-xl"
          >
            Cancelar
          </button>
          <button
            type="submit"
            class="px-5 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md"
          >
            Guardar Rota
          </button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useTenantStore } from '@/stores/tenant'
import apiClient from '@/api/client'
import StatCard from '@/components/common/StatCard.vue'
import Modal from '@/components/common/Modal.vue'
import {
  Bus,
  MapPin,
  Users,
  DollarSign,
  Plus,
  FileText,
  Clock,
  Printer
} from 'lucide-vue-next'

const tenantStore = useTenantStore()
const routes = ref([])
const vehicles = ref([])

const showAddRouteModal = ref(false)
const showAddVehicleModal = ref(false)
const showManifestModal = ref(false)
const activeManifest = ref(null)

const routeForm = ref({
  name: '',
  description: '',
  vehicle: null,
  monthly_fee: 30000.0,
})

const totalPassengersCount = computed(() => {
  return routes.value.reduce((acc, r) => acc + (r.total_students || 0), 0)
})

const totalMonthlyRevenue = computed(() => {
  return routes.value.reduce((acc, r) => acc + ((r.total_students || 0) * Number(r.monthly_fee || 0)), 0)
})

onMounted(async () => {
  await loadData()
})

async function loadData() {
  try {
    const [rRes, vRes] = await Promise.all([
      apiClient.get('/api/transport/routes/'),
      apiClient.get('/api/transport/vehicles/')
    ])
    routes.value = rRes.data
    vehicles.value = vRes.data
  } catch (err) {
    console.error('Error loading transport data', err)
  }
}

async function viewPassengerManifest(route) {
  try {
    const res = await apiClient.get(`/api/transport/routes/${route.id}/passengers/`)
    activeManifest.value = res.data
    showManifestModal.value = true
  } catch (err) {
    alert('Erro ao carregar folha de bordo: ' + err.message)
  }
}

async function saveRoute() {
  try {
    await apiClient.post('/api/transport/routes/', routeForm.value)
    showAddRouteModal.value = false
    await loadData()
  } catch (err) {
    alert('Erro ao guardar rota: ' + err.message)
  }
}

function printManifest() {
  const content = document.getElementById('manifest-print-area')
  if (!content) return
  const printWindow = window.open('', '', 'height=750,width=850')
  printWindow.document.write('<html><head><title>Folha de Bordo - Transporte Escolar</title>')
  printWindow.document.write('<script src="https://cdn.tailwindcss.com"><\/script>')
  printWindow.document.write('</head><body class="p-8 bg-white">')
  printWindow.document.write(content.innerHTML)
  printWindow.document.write('</body></html>')
  printWindow.document.close()
  setTimeout(() => {
    printWindow.focus()
    printWindow.print()
    printWindow.close()
  }, 400)
}

function formatCurrency(val) {
  const currency = tenantStore.currentSchool?.currency || 'Kz'
  const formatted = new Intl.NumberFormat('pt-AO', {
    maximumFractionDigits: 0
  }).format(val || 0)
  return `${formatted} ${currency}`
}
</script>
