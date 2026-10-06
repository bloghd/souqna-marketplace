<template>
  <div v-if="totalPages > 1" class="flex items-center justify-center gap-2 mt-8 select-none">
    <button
      :disabled="!hasPrevious"
      @click="$emit('change', currentPage - 1)"
      class="px-3 py-1.5 rounded-lg border border-gray-200 text-sm font-medium transition-colors disabled:opacity-40 disabled:cursor-not-allowed hover:bg-gray-50"
    >
      السابق
    </button>

    <div class="flex items-center gap-1">
      <span class="text-sm font-semibold text-gray-700 px-3 py-1 rounded-lg bg-gray-100">
        صفحة {{ currentPage }} من {{ totalPages }}
      </span>
    </div>

    <button
      :disabled="!hasNext"
      @click="$emit('change', currentPage + 1)"
      class="px-3 py-1.5 rounded-lg border border-gray-200 text-sm font-medium transition-colors disabled:opacity-40 disabled:cursor-not-allowed hover:bg-gray-50"
    >
      التالي
    </button>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  currentPage: number
  totalPages: number
  hasNext: boolean
  hasPrevious: boolean
}>()

defineEmits<{
  (e: 'change', page: number): void
}>()
</script>
