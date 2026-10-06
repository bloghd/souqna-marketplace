import { defineStore } from 'pinia'
import type { Listing } from '~/types/models'

interface PaginationInfo {
  total_count: number
  total_pages: number
  current_page: number
  page_size: number
  has_next: boolean
  has_previous: boolean
}

export const useSearchStore = defineStore('search', () => {
  const loading = ref(false)
  const results = ref<Listing[]>([])
  const pagination = ref<PaginationInfo | null>(null)
  const currentPage = ref(1)

  const { getApiBaseUrl } = useApi()

  const filters = reactive({
    q: '',
    category: null as number | null,
    condition: '' as string,
    minPrice: '',
    maxPrice: '',
    location: '',
    sort: 'newest'
  })

  // تحديد عدد العناصر بحسب عرض الشاشة: 8 للموبايل، 16 للكمبيوتر
  function getResponsivePageSize() {
    if (typeof window !== 'undefined' && window.innerWidth < 768) {
      return 8
    }
    return 16
  }

  async function executeSearch(page = 1) {
    loading.value = true
    currentPage.value = page
    try {
      const activeFilters = Object.fromEntries(
        Object.entries(filters).filter(([_, v]) => v !== '' && v !== null)
      )

      const queryParams: Record<string, string> = {
        ...activeFilters,
        page: page.toString(),
        page_size: getResponsivePageSize().toString()
      }

      const res = await $fetch<{
        success?: boolean
        data: Listing[]
        pagination?: PaginationInfo
      }>(`${getApiBaseUrl()}/search/`, {
        query: queryParams
      })

      results.value = res.data || []
      if (res.pagination) {
        pagination.value = res.pagination
      }
    } catch (error) {
      console.error('Search failed:', error)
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
    loading,
    results,
    filters,
    pagination,
    currentPage,
    executeSearch,
    resetFilters
  }
})
