import { defineStore } from 'pinia'
import type { Listing } from '~/types/models'

export interface PaginationInfo {
  total_count: number
  total_pages: number
  current_page: number
  page_size: number
  has_next: boolean
  has_previous: boolean
}

export const useListingStore = defineStore('listing', () => {
  const latestListings = ref<Listing[]>([])
  const pagination = ref<PaginationInfo | null>(null)
  const loading = ref(false)

  function getResponsivePageSize() {
    if (typeof window !== 'undefined' && window.innerWidth < 768) {
      return 8
    }
    return 16
  }

  async function fetchLatest(page = 1) {
    loading.value = true
    try {
      const api = useApi()
      const res: any = await api('/listings/', {
        query: {
          page: page.toString(),
          page_size: getResponsivePageSize().toString()
        }
      })
      if (Array.isArray(res)) {
        latestListings.value = res
      } else if (res.data) {
        latestListings.value = Array.isArray(res.data) ? res.data : (res.data.results || [])
        if (res.pagination) {
          pagination.value = res.pagination
        }
      }
    } catch (error) {
      console.error('فشل جلب الإعلانات', error)
    } finally {
      loading.value = false
    }
  }

  return { latestListings, pagination, loading, fetchLatest }
})
