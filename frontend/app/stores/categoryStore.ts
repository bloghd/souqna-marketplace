import { defineStore } from 'pinia'
import type { Category } from '~/types/models'

export const useCategoryStore = defineStore('category', () => {
  const categories = ref<Category[]>([])
  const loading = ref(false)

  async function fetchCategories() {
    if (categories.value.length) return // Caching
    loading.value = true
    try {
      const res = await $fetch<{data: Category[]}>('/api/categories')
      categories.value = res.data
    } catch (error) {
      console.error('فشل جلب الفئات', error)
    } finally {
      loading.value = false
    }
  }

  return { categories, loading, fetchCategories }
})
