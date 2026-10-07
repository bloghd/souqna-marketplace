import { defineStore } from 'pinia'
import { useAuthStore } from './authStore'
import { useToast } from '~/composables/useToast'

export interface ChatUser {
  id: number
  name: string
  avatar: string | null
}

export interface ConversationItem {
  id: number
  otherUser: ChatUser
  lastMessage: string
  unreadCount: number
  listingTitle: string
  listingPrice: string
  listingImage: string | null
  updated_at: string
}

export interface ChatMessage {
  id: number
  senderId: number
  text: string
  createdAt: string
  isRead: boolean
}

export const useChatStore = defineStore('chat', () => {
  const conversations = ref<ConversationItem[]>([])
  const activeConversationId = ref<number | null>(null)
  const activeMessages = ref<ChatMessage[]>([])
  const loading = ref(false)
  const sending = ref(false)
  const totalUnreadCount = ref(0)
  const isFirstCheck = ref(true)

  let unreadPollTimer: any = null
  let pollingInterval: any = null

  const authStore = useAuthStore()
  const { getApiBaseUrl } = useApi()
  const myId = computed(() => authStore.user?.id || null)

  function getAuthHeaders() {
    return {
      Authorization: `Bearer ${authStore.token}`
    }
  }

  async function fetchUnreadCount() {
    if (!authStore.isLoggedIn) {
      totalUnreadCount.value = 0
      isFirstCheck.value = true
      return
    }

    try {
      const api = useApi()
      const res = await api<{ success: boolean; unreadCount: number }>(`/chat/unread-count/`, {
        headers: getAuthHeaders()
      })

      if (res && res.success) {
        const previousCount = totalUnreadCount.value
        totalUnreadCount.value = res.unreadCount

        // تنبيه المستخدم إذا زادت الرسائل غير المقروءة وليس أول فحص بعد تسجيل الدخول
        if (!isFirstCheck.value && res.unreadCount > previousCount) {
          const toast = useToast()
          const diff = res.unreadCount - previousCount
          toast.info(
            diff === 1 ? 'وصلتك رسالة جديدة في محادثاتك' : `وصلتك ${diff} رسائل جديدة`,
            'محادثة جديدة',
            { actionUrl: '/messages', playSound: true }
          )
        }

        isFirstCheck.value = false
      }
    } catch {
      // صامت لتفادي إزعاج المستخدم أثناء background polling
    }
  }

  function startGlobalUnreadPolling() {
    if (unreadPollTimer) return
    isFirstCheck.value = true
    fetchUnreadCount()
    unreadPollTimer = setInterval(() => {
      fetchUnreadCount()
    }, 10000)
  }

  function stopGlobalUnreadPolling() {
    if (unreadPollTimer) {
      clearInterval(unreadPollTimer)
      unreadPollTimer = null
    }
    isFirstCheck.value = true
  }

  async function fetchConversations() {
    if (!authStore.isLoggedIn) return
    loading.value = true
    try {
      const api = useApi()
      const res = await api<{ success: boolean; data: ConversationItem[] }>(`/chat/conversations/`, {
        headers: getAuthHeaders()
      })
      if (res.success) {
        conversations.value = res.data
      }
    } catch (e) {
      console.error('Error fetching conversations:', e)
    } finally {
      loading.value = false
    }
  }

  async function fetchMessages(conversationId: number, silent = false) {
    if (!authStore.isLoggedIn) return
    if (!silent) loading.value = true
    try {
      const api = useApi()
      const res = await api<{ success: boolean; data: ChatMessage[] }>(`/chat/conversations/${conversationId}/messages/`, {
        headers: getAuthHeaders()
      })
      if (res.success) {
        if (JSON.stringify(res.data) !== JSON.stringify(activeMessages.value)) {
          activeMessages.value = res.data
        }
      }
    } catch (e) {
      console.error('Error fetching messages:', e)
    } finally {
      if (!silent) loading.value = false
    }
  }

  function startPolling(conversationId: number) {
    stopPolling()
    activeConversationId.value = conversationId
    fetchMessages(conversationId, false)
    pollingInterval = setInterval(() => {
      if (activeConversationId.value === conversationId) {
        fetchMessages(conversationId, true)
      }
    }, 3000)
  }

  function stopPolling() {
    if (pollingInterval) {
      clearInterval(pollingInterval)
      pollingInterval = null
    }
    activeConversationId.value = null
  }

  async function sendMessage(text: string) {
    if (!text.trim() || !activeConversationId.value || !authStore.isLoggedIn) return
    sending.value = true
    const convId = activeConversationId.value

    try {
      const api = useApi()
      const res = await api<{ success: boolean; data: ChatMessage }>(`/chat/conversations/${convId}/messages/`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: { content: text }
      })

      if (res.success) {
        activeMessages.value.push(res.data)
        const targetConv = conversations.value.find(c => c.id === convId)
        if (targetConv) {
          targetConv.lastMessage = res.data.text
        }
      }
    } catch (e) {
      console.error('Error sending message:', e)
    } finally {
      sending.value = false
    }
  }

  return {
    conversations,
    activeConversationId,
    activeMessages,
    loading,
    sending,
    myId,
    totalUnreadCount,
    fetchConversations,
    fetchMessages,
    startPolling,
    stopPolling,
    sendMessage,
    fetchUnreadCount,
    startGlobalUnreadPolling,
    stopGlobalUnreadPolling
  }
})
