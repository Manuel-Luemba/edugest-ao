<template>
  <div class="space-y-6">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-black text-slate-800 tracking-tight flex items-center gap-2.5">
          <CreditCard class="w-7 h-7 text-indigo-600" />
          Gestão Financeira & Propinas
        </h1>
        <p class="text-xs text-slate-500 mt-1">
          Emissão em lote de mensalidades/propinas, liquidação de faturas, recibos e controlo de tesouraria.
        </p>
      </div>

      <div class="flex items-center gap-2">
        <button
          @click="openDailyClosingModal"
          class="px-4 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <CalendarCheck class="w-4 h-4" />
          Fecho de Caixa Diário
        </button>

        <button
          v-if="authStore.isAdmin"
          @click="showBulkModal = true"
          class="px-4 py-2.5 bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs rounded-xl shadow-md transition-all flex items-center gap-2"
        >
          <Layers class="w-4 h-4" />
          Emitir Propinas em Lote
        </button>
      </div>
    </div>

    <!-- 4 Financial StatCards -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <StatCard
        title="Total Faturado"
        :value="formatCurrency(metrics.total_billed)"
        subtitle="em faturas emitidas"
        variant="indigo"
      >
        <template #icon>
          <Receipt class="w-6 h-6 text-indigo-600" />
        </template>
      </StatCard>

      <StatCard
        title="Receita Liquidada"
        :value="formatCurrency(metrics.total_paid)"
        subtitle="pagamentos confirmados"
        variant="emerald"
      >
        <template #icon>
          <CheckCircle2 class="w-6 h-6 text-emerald-600" />
        </template>
      </StatCard>

      <StatCard
        title="A Receber / Pendente"
        :value="formatCurrency(metrics.total_outstanding)"
        :subtitle="`${metrics.counts?.pending || 0} faturas abertas`"
        variant="amber"
      >
        <template #icon>
          <Clock class="w-6 h-6 text-amber-600" />
        </template>
      </StatCard>

      <StatCard
        title="Em Atraso / Dívidas"
        :value="metrics.counts?.overdue || 0"
        subtitle="faturas vencidas"
        variant="rose"
      >
        <template #icon>
          <AlertTriangle class="w-6 h-6 text-rose-600" />
        </template>
      </StatCard>
    </div>

    <!-- Invoices Table Container -->
    <div class="bg-white rounded-3xl shadow-sm border border-slate-100 overflow-hidden">
      <!-- Status Filter Tabs -->
      <div class="p-4 border-b border-slate-100 flex flex-wrap items-center justify-between gap-3 bg-slate-50/50">
        <div class="flex items-center gap-2 text-xs">
          <button
            v-for="st in statusFilters"
            :key="st.id"
            @click="filterStatus = st.id; loadInvoices()"
            class="px-3.5 py-1.5 rounded-xl font-bold transition-all"
            :class="filterStatus === st.id ? 'bg-indigo-600 text-white shadow-sm' : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'"
          >
            {{ st.label }}
          </button>
        </div>

        <span class="text-xs font-bold text-slate-500">
          {{ filteredInvoices.length }} Faturas Encontradas
        </span>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left text-xs">
          <thead>
            <tr class="bg-slate-50/80 border-b border-slate-100 text-slate-400 uppercase font-semibold">
              <th class="py-3 px-5">Guia / Fatura</th>
              <th class="py-3 px-5">Aluno</th>
              <th class="py-3 px-5">Descrição da Taxa</th>
              <th class="py-3 px-5">Mês Ref.</th>
              <th class="py-3 px-5">Vencimento</th>
              <th class="py-3 px-5">Valor</th>
              <th class="py-3 px-5 text-center">Estado</th>
              <th class="py-3 px-5 text-right">Ação</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-slate-700 font-medium">
            <tr v-for="inv in filteredInvoices" :key="inv.id" class="hover:bg-slate-50/60 transition-colors">
              <td class="py-3.5 px-5 font-mono font-bold text-indigo-700">{{ inv.invoice_number }}</td>
              <td class="py-3.5 px-5 font-bold text-slate-800">
                {{ inv.student_name }}
                <span class="block text-[10px] text-slate-400 font-mono">Proc: {{ inv.student_number }}</span>
              </td>
              <td class="py-3.5 px-5">{{ inv.fee_category_name }}</td>
              <td class="py-3.5 px-5 font-bold">{{ monthName(inv.month) }}</td>
              <td class="py-3.5 px-5 font-mono text-slate-500">{{ inv.due_date }}</td>
              <td class="py-3.5 px-5 font-bold text-slate-900">{{ formatCurrency(inv.total_due) }}</td>
              <td class="py-3.5 px-5 text-center">
                <span
                  class="px-2.5 py-1 rounded-full text-[10px] font-extrabold uppercase"
                  :class="statusBadgeClass(inv.status)"
                >
                  {{ statusText(inv.status) }}
                </span>
              </td>
              <td class="py-3.5 px-5 text-right flex items-center justify-end gap-2">
                <button
                  v-if="inv.status !== 'PAID'"
                  @click="openPaymentModal(inv)"
                  class="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-[11px] rounded-lg transition-colors shadow-sm"
                >
                  Pagar
                </button>
                <button
                  v-if="inv.payments && inv.payments.length > 0"
                  @click="openReceiptModal(inv)"
                  class="px-2.5 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-bold text-[11px] rounded-lg border border-indigo-200 transition-colors flex items-center gap-1"
                  title="Ver Recibo Oficial"
                >
                  <Receipt class="w-3.5 h-3.5" /> Recibo
                </button>
                <span v-else-if="inv.status === 'PAID'" class="text-xs font-bold text-emerald-600 flex items-center gap-1">
                  <CheckCircle2 class="w-3.5 h-3.5" /> Liquidado
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal: Recibo Oficial de Pagamento (Formato A4 / Talão Térmico POS) -->
    <Modal v-model="showReceiptModal" title="Recibo Oficial de Pagamento" size="lg">
      <div v-if="receiptInvoice" class="space-y-6">
        <!-- Printable Receipt Box -->
        <div id="receipt-print-area" class="bg-white border-2 border-dashed border-slate-300 rounded-2xl p-6 sm:p-8 text-slate-800">
          <!-- Header -->
          <div class="border-b border-slate-200 pb-4 text-center">
            <h3 class="text-lg font-black uppercase text-slate-900 tracking-tight">
              {{ tenantStore.currentSchool?.name || 'Colégio Esperança Internacional' }}
            </h3>
            <p class="text-[11px] text-slate-500 font-medium">
              {{ tenantStore.currentSchool?.address || 'Luanda, Angola' }} • Tel: {{ tenantStore.currentSchool?.phone || '+244 923 000 111' }}
            </p>
            <div class="mt-2 inline-block px-3 py-1 bg-emerald-50 text-emerald-700 font-black text-xs uppercase tracking-wider rounded-full border border-emerald-200">
              Recibo Oficial de Quitação
            </div>
          </div>

          <!-- Metadata -->
          <div class="py-4 border-b border-slate-200 grid grid-cols-2 gap-4 text-xs">
            <div>
              <p class="text-slate-400 text-[10px] uppercase font-bold">Nº do Recibo / Fatura</p>
              <p class="font-mono font-extrabold text-indigo-700 text-sm">{{ receiptInvoice.invoice_number }}</p>
            </div>
            <div class="text-right">
              <p class="text-slate-400 text-[10px] uppercase font-bold">Data de Emissão</p>
              <p class="font-bold">{{ latestPayment(receiptInvoice)?.payment_date || new Date().toISOString().slice(0, 10) }}</p>
            </div>
            <div>
              <p class="text-slate-400 text-[10px] uppercase font-bold">Nome do Aluno</p>
              <p class="font-bold text-slate-900">{{ receiptInvoice.student_name }}</p>
              <p class="text-[10px] text-slate-400 font-mono">Processo Nº {{ receiptInvoice.student_number }}</p>
            </div>
            <div class="text-right">
              <p class="text-slate-400 text-[10px] uppercase font-bold">Forma de Pagamento</p>
              <p class="font-bold text-slate-800">{{ latestPayment(receiptInvoice)?.payment_method || 'Multicaixa' }}</p>
              <p class="text-[10px] text-slate-400 font-mono">Ref: {{ latestPayment(receiptInvoice)?.transaction_ref || 'N/A' }}</p>
            </div>
          </div>

          <!-- Detail Items -->
          <div class="py-4 border-b border-slate-200">
            <table class="w-full text-xs text-left">
              <thead>
                <tr class="text-slate-400 text-[10px] uppercase font-semibold border-b border-slate-100">
                  <th class="pb-2">Descrição</th>
                  <th class="pb-2 text-center">Referência</th>
                  <th class="pb-2 text-right">Montante</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-100 font-medium">
                <tr>
                  <td class="py-2.5 font-bold text-slate-800">{{ receiptInvoice.fee_category_name }}</td>
                  <td class="py-2.5 text-center">{{ monthName(receiptInvoice.month) }} / {{ receiptInvoice.academic_year_name }}</td>
                  <td class="py-2.5 text-right font-bold">{{ formatCurrency(receiptInvoice.amount) }}</td>
                </tr>
                <tr v-if="receiptInvoice.fine_amount > 0">
                  <td class="py-2 text-rose-600">Multa por Atraso</td>
                  <td class="py-2 text-center">-</td>
                  <td class="py-2 text-right font-bold text-rose-600">+ {{ formatCurrency(receiptInvoice.fine_amount) }}</td>
                </tr>
                <tr v-if="receiptInvoice.discount_amount > 0">
                  <td class="py-2 text-emerald-600">Desconto / Bolsa</td>
                  <td class="py-2 text-center">-</td>
                  <td class="py-2 text-right font-bold text-emerald-600">- {{ formatCurrency(receiptInvoice.discount_amount) }}</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Total -->
          <div class="pt-4 flex items-center justify-between text-xs">
            <span class="text-slate-500 font-bold">Total Liquidado:</span>
            <span class="text-xl font-black text-emerald-600 font-mono">{{ formatCurrency(receiptInvoice.total_due) }}</span>
          </div>

          <!-- Signatures -->
          <div class="mt-8 pt-6 border-t border-slate-200 grid grid-cols-2 gap-8 text-center text-[10px] text-slate-500">
            <div>
              <div class="border-b border-slate-300 w-3/4 mx-auto mb-1"></div>
              <span>O Encarregado / Depositante</span>
            </div>
            <div>
              <div class="border-b border-slate-300 w-3/4 mx-auto mb-1"></div>
              <span>A Tesouraria / Caixa Autorizado</span>
            </div>
          </div>
        </div>

        <!-- Actions -->
        <div class="flex items-center justify-end gap-3">
          <button
            @click="showReceiptModal = false"
            class="px-4 py-2 border border-slate-200 text-slate-600 font-bold text-xs rounded-xl"
          >
            Fechar
          </button>
          <button
            @click="printReceipt"
            class="px-5 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md flex items-center gap-2"
          >
            <Printer class="w-4 h-4" />
            Imprimir Recibo
          </button>
        </div>
      </div>
    </Modal>

    <!-- Modal: Fecho de Caixa Diário (Prestação de Contas da Tesouraria) -->
    <Modal v-model="showClosingModal" title="Fecho de Caixa Diário da Tesouraria" size="lg">
      <div v-if="closingData" class="space-y-6">
        <!-- Date Selector -->
        <div class="flex items-center justify-between bg-slate-50 p-3 rounded-2xl border border-slate-200">
          <span class="text-xs font-bold text-slate-700">Data de Referência:</span>
          <input
            v-model="closingDate"
            type="date"
            @change="loadDailyClosing"
            class="px-3 py-1.5 bg-white border border-slate-200 rounded-xl text-xs font-bold text-slate-800"
          />
        </div>

        <!-- Printable Daily Sheet -->
        <div id="closing-print-area" class="bg-white border-2 border-slate-800 rounded-2xl p-6 sm:p-8 text-slate-800">
          <div class="border-b-2 border-slate-900 pb-4 text-center">
            <h3 class="text-base font-black uppercase text-slate-900 tracking-tight">
              {{ closingData.school_name }}
            </h3>
            <p class="text-[11px] text-slate-500 font-semibold uppercase tracking-wider">
              Direção Financeira • Relatório Diário de Arrecadação de Receitas
            </p>
            <div class="mt-2 inline-block px-3 py-1 bg-slate-100 text-slate-800 font-extrabold text-xs uppercase rounded-full">
              Fecho do Dia: {{ closingData.date_formatted }}
            </div>
          </div>

          <!-- Total Balance Highlights -->
          <div class="grid grid-cols-2 gap-4 py-4 border-b border-slate-200 text-center">
            <div class="p-3 bg-slate-50 rounded-xl border border-slate-200">
              <span class="text-[10px] text-slate-400 font-bold uppercase">Volume de Operações</span>
              <p class="text-xl font-black text-slate-800">{{ closingData.total_transactions }} transações</p>
            </div>
            <div class="p-3 bg-emerald-50 rounded-xl border border-emerald-200">
              <span class="text-[10px] text-emerald-600 font-bold uppercase">Total Arrecadado</span>
              <p class="text-xl font-black text-emerald-700 font-mono">{{ formatCurrency(closingData.total_amount) }}</p>
            </div>
          </div>

          <!-- Summary by Method -->
          <div class="py-4 border-b border-slate-200">
            <h4 class="text-xs font-black uppercase text-slate-700 mb-2">Desdobramento por Forma de Pagamento</h4>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div
                v-for="m in closingData.by_method"
                :key="m.method"
                class="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex items-center justify-between text-xs"
              >
                <div>
                  <p class="font-extrabold text-slate-800">{{ m.method }}</p>
                  <p class="text-[10px] text-slate-400 font-medium">{{ m.count }} recebimento(s)</p>
                </div>
                <span class="font-bold text-slate-900 font-mono">{{ formatCurrency(m.total) }}</span>
              </div>
            </div>
          </div>

          <!-- Detailed list -->
          <div class="py-4">
            <h4 class="text-xs font-black uppercase text-slate-700 mb-2">Discriminação das Transações do Dia</h4>
            <table class="w-full text-left text-xs">
              <thead>
                <tr class="border-b border-slate-200 text-slate-400 text-[10px] uppercase font-bold">
                  <th class="pb-1.5">Recibo</th>
                  <th class="pb-1.5">Aluno</th>
                  <th class="pb-1.5">Forma</th>
                  <th class="pb-1.5 text-right">Montante</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-100 font-medium">
                <tr v-for="t in closingData.transactions" :key="t.id">
                  <td class="py-2 font-mono font-bold text-indigo-700">{{ t.receipt_number }}</td>
                  <td class="py-2">{{ t.student_name }}</td>
                  <td class="py-2 font-mono text-[10px] text-slate-500">{{ t.method }}</td>
                  <td class="py-2 text-right font-bold font-mono">{{ formatCurrency(t.amount) }}</td>
                </tr>
                <tr v-if="closingData.transactions.length === 0">
                  <td colspan="4" class="py-4 text-center text-slate-400">Nenhum pagamento liquidado nesta data.</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Official Signatures -->
          <div class="mt-8 pt-6 border-t-2 border-slate-300 grid grid-cols-2 gap-8 text-center text-[10px] text-slate-500">
            <div>
              <div class="border-b border-slate-400 w-3/4 mx-auto mb-1"></div>
              <span>O Tesoureiro / Operador de Caixa</span>
            </div>
            <div>
              <div class="border-b border-slate-400 w-3/4 mx-auto mb-1"></div>
              <span>O Diretor Geral / Administrativo</span>
            </div>
          </div>
        </div>

        <div class="flex items-center justify-end gap-3">
          <button
            @click="showClosingModal = false"
            class="px-4 py-2 border border-slate-200 text-slate-600 font-bold text-xs rounded-xl"
          >
            Fechar
          </button>
          <button
            @click="printClosing"
            class="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs rounded-xl shadow-md flex items-center gap-2"
          >
            <Printer class="w-4 h-4" />
            Imprimir Relatório de Fecho
          </button>
        </div>
      </div>
    </Modal>

    <!-- Modal: Liquidar Pagamento -->
    <Modal v-model="showPayModal" title="Registar Pagamento & Emitir Recibo">
      <form v-if="selectedInvoice" @submit.prevent="handleRegisterPayment" class="space-y-4">
        <div class="p-3 bg-slate-50 rounded-2xl border border-slate-100 flex items-center justify-between text-xs">
          <div>
            <p class="font-bold text-slate-800">{{ selectedInvoice.student_name }}</p>
            <p class="text-slate-400 text-[11px]">{{ selectedInvoice.fee_category_name }} • {{ selectedInvoice.invoice_number }}</p>
          </div>
          <div class="text-right">
            <span class="text-xs font-extrabold text-indigo-700">{{ formatCurrency(selectedInvoice.total_due) }}</span>
            <p class="text-[10px] text-slate-400">Total a Pagar</p>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Valor a Liquidar</label>
            <input
              v-model.number="paymentForm.amount_paid"
              type="number"
              required
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold text-slate-800"
            />
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Método de Pagamento</label>
            <select
              v-model="paymentForm.payment_method"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold"
            >
              <option value="MULTICAIXA_EXPRESS">Multicaixa Express</option>
              <option value="TRANSFER">Transferência Bancária</option>
              <option value="PIX">PIX</option>
              <option value="CASH">Numerário / Caixa</option>
            </select>
          </div>
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Nº do Comprovativo / RUPE / Referência</label>
          <input
            v-model="paymentForm.transaction_ref"
            type="text"
            placeholder="Ex: MCX-9823102 ou REF-BFA-1102"
            class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-mono font-medium"
          />
        </div>

        <div class="pt-4 flex items-center justify-end gap-3 border-t border-slate-100">
          <button
            type="button"
            @click="showPayModal = false"
            class="px-4 py-2 border border-slate-200 text-slate-600 font-bold text-xs rounded-xl"
          >
            Cancelar
          </button>
          <button
            type="submit"
            class="px-5 py-2 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs rounded-xl shadow-md transition-all"
          >
            Confirmar Pagamento & Emitir Recibo
          </button>
        </div>
      </form>
    </Modal>

    <!-- Modal: Emissão em Lote de Propinas -->
    <Modal v-model="showBulkModal" title="Emissão de Propinas Mensais em Lote">
      <form @submit.prevent="handleBulkGenerate" class="space-y-4">
        <p class="text-xs text-slate-500">
          Esta ação irá gerar automaticamente faturas de propina para todos os alunos com matrícula ativa no ano letivo.
        </p>

        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Mês de Cobrança</label>
            <select
              v-model="bulkForm.month"
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold"
            >
              <option :value="1">Janeiro</option>
              <option :value="2">Fevereiro</option>
              <option :value="3">Março</option>
              <option :value="4">Abril</option>
              <option :value="5">Maio</option>
              <option :value="6">Junho</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">Data de Vencimento</label>
            <input
              v-model="bulkForm.due_date"
              type="date"
              required
              class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-medium"
            />
          </div>
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 mb-1">Valor Padrão da Propina</label>
          <input
            v-model.number="bulkForm.amount"
            type="number"
            required
            class="w-full px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs font-bold"
          />
        </div>

        <div class="pt-4 flex items-center justify-end gap-3 border-t border-slate-100">
          <button
            type="button"
            @click="showBulkModal = false"
            class="px-4 py-2 border border-slate-200 text-slate-600 font-bold text-xs rounded-xl"
          >
            Cancelar
          </button>
          <button
            type="submit"
            class="px-5 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs rounded-xl shadow-md transition-all"
          >
            Gerar Faturas Agora
          </button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useTenantStore } from '@/stores/tenant'
import apiClient from '@/api/client'
import StatCard from '@/components/common/StatCard.vue'
import Modal from '@/components/common/Modal.vue'
import {
  CreditCard,
  Receipt,
  CheckCircle2,
  Clock,
  AlertTriangle,
  Layers,
  Printer,
  CalendarCheck
} from 'lucide-vue-next'

const authStore = useAuthStore()
const tenantStore = useTenantStore()

const metrics = ref({
  total_billed: 0,
  total_paid: 0,
  total_outstanding: 0,
  counts: { paid: 0, pending: 0, overdue: 0 }
})

const invoices = ref([])
const filterStatus = ref('ALL')
const statusFilters = [
  { id: 'ALL', label: 'Todas as Faturas' },
  { id: 'PAID', label: 'Liquidadas' },
  { id: 'PENDING', label: 'Pendentes' },
  { id: 'OVERDUE', label: 'Em Atraso' },
]

const showPayModal = ref(false)
const selectedInvoice = ref(null)
const paymentForm = ref({
  amount_paid: 0,
  payment_method: 'MULTICAIXA_EXPRESS',
  transaction_ref: '',
})

const showBulkModal = ref(false)
const bulkForm = ref({
  month: 4,
  due_date: '2026-04-10',
  amount: 28000.0,
})

const showReceiptModal = ref(false)
const receiptInvoice = ref(null)

const showClosingModal = ref(false)
const closingDate = ref(new Date().toISOString().slice(0, 10))
const closingData = ref(null)

async function openDailyClosingModal() {
  await loadDailyClosing()
  showClosingModal.value = true
}

async function loadDailyClosing() {
  try {
    const res = await apiClient.get('/api/finance/invoices/daily_closing/', {
      params: { date: closingDate.value }
    })
    closingData.value = res.data
  } catch (err) {
    console.error('Error loading daily closing', err)
  }
}

function printClosing() {
  const content = document.getElementById('closing-print-area')
  if (!content) return
  const printWindow = window.open('', '', 'height=750,width=850')
  printWindow.document.write('<html><head><title>Relatório de Fecho de Caixa</title>')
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

function openReceiptModal(inv) {
  receiptInvoice.value = inv
  showReceiptModal.value = true
}

function latestPayment(inv) {
  if (!inv || !inv.payments || inv.payments.length === 0) return null
  return inv.payments[inv.payments.length - 1]
}

function printReceipt() {
  const content = document.getElementById('receipt-print-area')
  if (!content) return
  const printWindow = window.open('', '', 'height=700,width=800')
  printWindow.document.write('<html><head><title>Recibo Oficial</title>')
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

const filteredInvoices = computed(() => {
  if (filterStatus.value === 'ALL') return invoices.value
  return invoices.value.filter(inv => inv.status === filterStatus.value)
})

onMounted(async () => {
  await loadMetrics()
  await loadInvoices()
})

async function loadMetrics() {
  try {
    const res = await apiClient.get('/api/finance/invoices/metrics/')
    metrics.value = res.data
  } catch (err) {
    console.error('Error loading metrics', err)
  }
}

async function loadInvoices() {
  try {
    const res = await apiClient.get('/api/finance/invoices/')
    invoices.value = res.data
  } catch (err) {
    console.error('Error loading invoices', err)
  }
}

function openPaymentModal(inv) {
  selectedInvoice.value = inv
  paymentForm.value = {
    amount_paid: inv.total_due,
    payment_method: 'MULTICAIXA_EXPRESS',
    transaction_ref: `REF-${Math.floor(100000 + Math.random() * 900000)}`,
  }
  showPayModal.value = true
}

async function handleRegisterPayment() {
  try {
    await apiClient.post('/api/finance/payments/', {
      invoice: selectedInvoice.value.id,
      amount_paid: paymentForm.value.amount_paid,
      payment_method: paymentForm.value.payment_method,
      transaction_ref: paymentForm.value.transaction_ref,
      notes: 'Pagamento registado no balcão'
    })
    showPayModal.value = false
    await loadMetrics()
    await loadInvoices()
  } catch (err) {
    alert('Erro ao registar pagamento: ' + err.message)
  }
}

async function handleBulkGenerate() {
  try {
    const yearRes = await apiClient.get('/api/academic/academic-years/current/')
    const catRes = await apiClient.get('/api/finance/categories/')
    const feeCatId = catRes.data.length > 0 ? catRes.data[0].id : 1

    await apiClient.post('/api/finance/invoices/generate_monthly/', {
      academic_year: yearRes.data.id,
      fee_category: feeCatId,
      month: bulkForm.value.month,
      due_date: bulkForm.value.due_date,
      amount: bulkForm.value.amount,
    })
    showBulkModal.value = false
    await loadMetrics()
    await loadInvoices()
  } catch (err) {
    alert('Erro ao gerar faturas: ' + err.message)
  }
}

function formatCurrency(val) {
  const currency = tenantStore.currentSchool?.currency || 'Kz'
  const formatted = new Intl.NumberFormat('pt-AO', {
    maximumFractionDigits: 0
  }).format(val || 0)
  return `${formatted} ${currency}`
}

function monthName(m) {
  const months = ['', 'Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']
  return months[m] || 'Mês'
}

function statusBadgeClass(status) {
  if (status === 'PAID') return 'bg-emerald-50 text-emerald-700 border border-emerald-200'
  if (status === 'PENDING') return 'bg-amber-50 text-amber-700 border border-amber-200'
  if (status === 'OVERDUE') return 'bg-rose-50 text-rose-700 border border-rose-200'
  return 'bg-slate-100 text-slate-700'
}

function statusText(status) {
  if (status === 'PAID') return 'Liquidado'
  if (status === 'PENDING') return 'A Pagar'
  if (status === 'OVERDUE') return 'Atrasado'
  return status
}
</script>
