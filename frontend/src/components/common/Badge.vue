<template>
  <span :class="badgeClass" class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold tracking-wide">
    <slot></slot>
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  variant: {
    type: String,
    default: 'slate' // emerald, amber, rose, indigo, sky, slate
  }
})

const badgeClass = computed(() => {
  const map = {
    emerald: 'bg-emerald-50 text-emerald-700 border border-emerald-200',
    amber: 'bg-amber-50 text-amber-700 border border-amber-200',
    rose: 'bg-rose-50 text-rose-700 border border-rose-200',
    indigo: 'bg-indigo-50 text-indigo-700 border border-indigo-200',
    sky: 'bg-sky-50 text-sky-700 border border-sky-200',
    slate: 'bg-slate-100 text-slate-700 border border-slate-200',
  }
  return map[props.variant] || map.slate
})
</script>
