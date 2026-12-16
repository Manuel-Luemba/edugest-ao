<template>
  <div class="bg-white rounded-2xl p-5 shadow-sm border border-slate-100 hover:shadow-md transition-shadow relative overflow-hidden group">
    <div class="flex items-center justify-between">
      <div>
        <p class="text-xs font-semibold tracking-wider text-slate-500 uppercase">{{ title }}</p>
        <h3 class="text-2xl font-extrabold text-slate-800 mt-1">{{ value }}</h3>
        <p v-if="subtitle" class="text-xs text-slate-400 mt-1 flex items-center gap-1">
          <span v-if="trend" :class="trendClass" class="font-medium inline-flex items-center">
            {{ trend }}
          </span>
          {{ subtitle }}
        </p>
      </div>
      <div :class="iconBgClass" class="w-12 h-12 rounded-xl flex items-center justify-center shrink-0 transition-transform group-hover:scale-110">
        <slot name="icon">
          <div class="w-6 h-6"></div>
        </slot>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  title: String,
  value: [String, Number],
  subtitle: String,
  trend: String,
  variant: {
    type: String,
    default: 'indigo' // indigo, emerald, amber, rose, sky
  }
})

const iconBgClass = computed(() => {
  const map = {
    indigo: 'bg-indigo-50 text-indigo-600',
    emerald: 'bg-emerald-50 text-emerald-600',
    amber: 'bg-amber-50 text-amber-600',
    rose: 'bg-rose-50 text-rose-600',
    sky: 'bg-sky-50 text-sky-600',
  }
  return map[props.variant] || map.indigo
})

const trendClass = computed(() => {
  if (props.trend?.startsWith('+')) return 'text-emerald-600'
  if (props.trend?.startsWith('-')) return 'text-rose-600'
  return 'text-slate-600'
})
</script>
