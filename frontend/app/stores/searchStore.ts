import { defineStore } from 'pinia'

export const useSearchStore = defineStore('search', () => {
  const filters = reactive({
    q: '',
    category: null as number | string | null,
    condition: '',
    minPrice: '',
    maxPrice: '',
    location: '',
    sort: 'newest'
  })

  const results = ref<any[]>([])
  const loading = ref(false)
  const currentPage = ref(1)
  const pagination = ref({
    total_count: 0,
    total_pages: 1,
    current_page: 1,
    has_next: false,
    has_previous: false
  })

  async function executeSearch(page = 1) {
    loading.value = true
    currentPage.value = page
    try {
      const api = useApi()
      const queryParams: Record<string, string> = {
        page: page.toString()
      }

      if (filters.q && filters.q.trim()) queryParams.q = filters.q.trim()
      if (filters.category !== null && filters.category !== undefined && String(filters.category).trim() !== '') {
        queryParams.category = String(filters.category)
      }
      if (filters.condition && filters.condition.trim()) queryParams.condition = filters.condition.trim()
      if (filters.minPrice && String(filters.minPrice).trim()) queryParams.minPrice = String(filters.minPrice).trim()
      if (filters.maxPrice && String(filters.maxPrice).trim()) queryParams.maxPrice = String(filters.maxPrice).trim()
      if (filters.location && filters.location.trim()) queryParams.location = filters.location.trim()
      if (filters.sort && filters.sort !== 'newest') queryParams.sort = filters.sort

      const res = await api<any>('/search/', {
        query: queryParams
      })

      const items = res?.data || res?.results || (Array.isArray(res) ? res : [])
      results.value = Array.isArray(items) ? items : []

      if (res?.pagination) {
        pagination.value = res.pagination
      } else if (res?.count !== undefined) {
        pagination.value = {
          total_count: res.count,
          total_pages: Math.ceil(res.count / 12) || 1,
          current_page: page,
          has_next: Boolean(res.next),
          has_previous: Boolean(res.previous)
        }
      }
    } catch (error) {
      console.error('Search execute error:', error)
      results.value = []
    } finally {
      loading.value = false
    }
  }

  function resetFilters() {
    filters.q = ''
    filters.category = null
    filters.condition = ''
    filters.minPrice = ''
    filters.maxPrice = ''
    filters.location = ''
    filters.sort = 'newest'
    executeSearch(1)
  }

  return {
    filters,
    results,
    loading,
    currentPage,
    pagination,
    executeSearch,
    resetFilters
  }
})
