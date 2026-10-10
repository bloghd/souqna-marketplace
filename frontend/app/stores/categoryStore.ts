import { defineStore } from 'pinia'
import type { Category } from '~/types/models'

export const useCategoryStore = defineStore('category', () => {
  const categories = ref<Category[]>([])
  const loading = ref(false)

  async function fetchCategories(force = false) {
    if (categories.value.length && !force) return
    loading.value = true
    try {
      const api = useApi()
      const res: any = await api('/categories/')
      categories.value = Array.isArray(res) ? res : (res.data || [])
    } catch (e) {
      console.error('Failed to fetch categories:', e)
    } finally {
      loading.value = false
    }
  }

  return { categories, loading, fetchCategories }
})
