import { defineStore } from 'pinia'
import { useAuthStore } from './authStore'

export const useFavoritesStore = defineStore('favorites', () => {
  const authStore = useAuthStore()
  const favoriteIds = ref<number[]>([])
  const favoriteListings = ref<any[]>([])
  const loading = ref(false)
  const isFetched = ref(false)

  async function fetchFavorites() {
    if (!authStore.isLoggedIn || loading.value) return
    loading.value = true
    try {
      const res = await $fetch<{ success: boolean, data: any[] }>(`${getApiBaseUrl()}/listings/favorites/my/`, {
        headers: {
          Authorization: `Bearer ${authStore.token}`
        }
      })
      if (res.success && Array.isArray(res.data)) {
        favoriteListings.value = res.data
        favoriteIds.value = res.data.map((item: any) => item.id)
      }
      isFetched.value = true
    } catch (e) {
      console.error('Failed to load favorites:', e)
    } finally {
      loading.value = false
    }
  }

  async function toggleFavorite(listing: any) {
    if (!authStore.isLoggedIn) {
      return navigateTo('/auth/login')
    }

    const listingId = listing.id
    const alreadyFav = favoriteIds.value.includes(listingId)

    if (alreadyFav) {
      favoriteIds.value = favoriteIds.value.filter(id => id !== listingId)
      favoriteListings.value = favoriteListings.value.filter(item => item.id !== listingId)
    } else {
      favoriteIds.value.push(listingId)
      favoriteListings.value.unshift(listing)
    }

    try {
      await $fetch(`${getApiBaseUrl()}/listings/favorites/toggle/${listingId}/`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${authStore.token}`
        }
      })
    } catch (e) {
      // استعادة الحالة عند الفشل
      if (alreadyFav) {
        favoriteIds.value.push(listingId)
        favoriteListings.value.unshift(listing)
      } else {
        favoriteIds.value = favoriteIds.value.filter(id => id !== listingId)
        favoriteListings.value = favoriteListings.value.filter(item => item.id !== listingId)
      }
    }
  }

  function isFavorite(listingId: number) {
    return favoriteIds.value.includes(listingId)
  }

  function reset() {
    favoriteIds.value = []
    favoriteListings.value = []
    isFetched.value = false
  }

  return {
    favoriteIds,
    favoriteListings,
    loading,
    isFetched,
    fetchFavorites,
    toggleFavorite,
    isFavorite,
    reset
  }
})
