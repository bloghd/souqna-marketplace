<template>
  <NuxtLink :to="`/category/${category.slug}`" class="flex flex-col items-center gap-2 p-3 bg-white rounded-2xl border border-gray-100 hover:border-primary-300 hover:shadow-md transition-all group">
    <div class="w-14 h-14 rounded-full bg-primary-50 flex items-center justify-center text-primary-600 group-hover:bg-primary-600 group-hover:text-white transition-colors">
      <Icon :name="category.icon" class="w-7 h-7" />
    </div>
    <span class="text-sm font-medium text-gray-700 text-center">{{ category.name }}</span>
  </NuxtLink>
</template>

<script setup lang="ts">
import type { Category } from '~/types/models'
defineProps<{ category: Category }>()
</script>
