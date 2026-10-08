import { defineStore } from 'pinia'

export interface NotificationItem {
  id: number
  verb: 'favorite' | 'price_drop' | 'message' | 'system'
  title: string
  description: string
  target_url: string
  is_read: boolean
  created_at: string
  actor_name: string
  time_ago: string
}

export const useNotificationsStore = defineStore('notifications', () => {
  const authStore = useAuthStore()
  const notifications = ref<NotificationItem[]>([])
  const unreadCount = ref<number>(0)
  const loading = ref<boolean>(false)
  let pollInterval: any = null

  async function fetchNotifications() {
    if (!authStore.isLoggedIn) {
      notifications.value = []
      unreadCount.value = 0
      return
    }

    try {
      loading.value = true
      const res = await $fetch<any>(`${getApiBaseUrl()}/notifications/`, {
        headers: {
          Authorization: `Bearer ${authStore.token}`
        }
      })
      if (res.success) {
        notifications.value = res.data || []
        unreadCount.value = res.unread_count || 0
      }
    } catch (err) {
      console.error('Error fetching notifications:', err)
    } finally {
      loading.value = false
    }
  }

  async function markAsRead(id: number) {
    if (!authStore.isLoggedIn) return
    try {
      // تحديث فوري في الواجهة (Optimistic UI)
      const target = notifications.value.find(n => n.id === id)
      if (target && !target.is_read) {
        target.is_read = true
        if (unreadCount.value > 0) unreadCount.value--
      }

      await $fetch<any>(`${getApiBaseUrl()}/notifications/${id}/read/`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${authStore.token}`
        }
      })
    } catch (err) {
      console.error('Error marking notification read:', err)
    }
  }

  async function markAllAsRead() {
    if (!authStore.isLoggedIn || unreadCount.value === 0) return
    try {
      notifications.value.forEach(n => { n.is_read = true })
      unreadCount.value = 0

      await $fetch<any>(`${getApiBaseUrl()}/notifications/read-all/`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${authStore.token}`
        }
      })
    } catch (err) {
      console.error('Error marking all notifications read:', err)
    }
  }

  function startPolling(intervalMs = 30000) {
    stopPolling()
    if (authStore.isLoggedIn) {
      fetchNotifications()
      pollInterval = setInterval(fetchNotifications, intervalMs)
    }
  }

  function stopPolling() {
    if (pollInterval) {
      clearInterval(pollInterval)
      pollInterval = null
    }
  }

  return {
    notifications,
    unreadCount,
    loading,
    fetchNotifications,
    markAsRead,
    markAllAsRead,
    startPolling,
    stopPolling
  }
})
