<template>
  <div class="fixed inset-0 z-[60] bg-gray-50 flex flex-col md:static md:z-auto md:h-[calc(100vh-140px)] md:rounded-2xl md:border md:border-gray-200 md:shadow-sm overflow-hidden">
    <!-- Header المحادثة -->
    <header class="bg-white px-4 py-3 border-b border-gray-100 flex items-center gap-3 shrink-0 shadow-sm relative z-10">
      <button @click="$router.push('/messages')" class="p-2 -ms-2 text-gray-500 hover:text-gray-900 transition-colors">
        <Icon name="lucide:arrow-right" class="w-6 h-6" />
      </button>

      <div class="relative shrink-0">
        <img
          :src="otherUser?.avatar"
          class="w-10 h-10 rounded-full border border-gray-200 object-cover"
        />
        <span
          class="absolute bottom-0 end-0 w-3 h-3 border-2 border-white rounded-full"
          :class="otherUser?.is_online ? 'bg-green-500' : 'bg-gray-400'"
        ></span>
      </div>

      <div class="flex-1 min-w-0">
        <h2 class="font-bold text-gray-900 truncate leading-tight">{{ otherUser?.name || 'جاري التحميل...' }}</h2>
        <span
          class="text-[11px] font-medium block"
          :class="otherUser?.is_online ? 'text-green-600' : 'text-gray-400'"
        >
          {{ otherUser?.is_online ? 'متصل الآن' : (otherUser?.last_seen || 'غير متصل') }}
        </span>
      </div>
    </header>

    <!-- كارت الإعلان المصغر -->
    <div v-if="currentConv?.listingTitle" class="bg-emerald-50/50 p-2.5 px-4 border-b border-emerald-100/50 flex items-center gap-3 shrink-0">
      <img
        :src="currentConv?.listingImage || 'https://placehold.co/100x100?text=No+Image'"
        class="w-11 h-11 rounded-lg object-cover border border-emerald-100"
      />
      <div class="flex-1 min-w-0">
        <h4 class="text-xs font-bold text-gray-900 truncate">{{ currentConv.listingTitle }}</h4>
        <p class="text-xs text-primary-600 font-extrabold mt-0.5">
          {{ Number(currentConv.listingPrice).toLocaleString('ar-EG') }} ج.م
        </p>
      </div>
    </div>

    <!-- منطقة عرض الرسائل -->
    <div ref="messagesContainer" class="flex-1 overflow-y-auto p-4 space-y-3">
      <div v-if="loadingMessages && !chatStore.activeMessages.length" class="text-center py-10 text-gray-400">
        <Icon name="lucide:loader-2" class="w-7 h-7 mx-auto animate-spin text-primary-600 mb-2" />
        <p class="text-xs">جاري تحميل الرسائل...</p>
      </div>

      <div v-else-if="!chatStore.activeMessages.length" class="text-center py-12 text-gray-400">
        <Icon name="lucide:message-square-dashed" class="w-10 h-10 mx-auto text-gray-300 mb-2" />
        <p class="text-xs">لا توجد رسائل سابقة. أرسل استفسارك الآن للبائع!</p>
      </div>

      <div
        v-for="msg in chatStore.activeMessages"
        :key="msg.id"
        class="flex flex-col"
        :class="msg.senderId === authStore.user?.id ? 'items-end' : 'items-start'"
      >
        <div
          class="max-w-[80%] px-4 py-2.5 rounded-2xl text-xs sm:text-sm leading-relaxed"
          :class="msg.senderId === authStore.user?.id
            ? 'bg-primary-600 text-white rounded-br-none shadow-sm'
            : 'bg-white text-gray-800 border border-gray-100 rounded-bl-none shadow-sm'"
        >
          {{ msg.text }}
        </div>
        <span class="text-[10px] text-gray-400 mt-1 px-1">
          {{ msg.createdAt }}
        </span>
      </div>
    </div>

    <!-- شريط الإدخال والإرسال -->
    <div class="bg-white p-3 border-t border-gray-100 shrink-0">
      <form @submit.prevent="handleSend" class="flex items-center gap-2">
        <input
          v-model="newMessage"
          type="text"
          placeholder="اكتب رسالتك هنا..."
          class="flex-1 bg-gray-50 border border-gray-200 rounded-xl px-4 py-2.5 text-xs outline-none focus:ring-2 focus:ring-primary-500 transition"
        />
        <button
          type="submit"
          :disabled="!newMessage.trim() || sending"
          class="w-10 h-10 rounded-xl bg-primary-600 text-white flex items-center justify-center hover:bg-primary-700 disabled:opacity-50 transition shrink-0"
        >
          <Icon v-if="!sending" name="lucide:send" class="w-5 h-5 ms-0.5" />
          <Icon v-else name="lucide:loader-2" class="w-5 h-5 animate-spin" />
        </button>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: ['auth'] })

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const chatStore = useChatStore()

const convId = computed(() => Number(route.params.id))
const newMessage = ref('')
const sending = ref(false)
const loadingMessages = ref(true)
const messagesContainer = ref<HTMLElement | null>(null)

const currentConv = computed(() => {
  return chatStore.conversations.find(c => c.id === convId.value)
})

const otherUser = computed(() => {
  return currentConv.value?.otherUser
})

function scrollToBottom() {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

async function handleSend() {
  const text = newMessage.value.trim()
  if (!text || sending.value) return

  sending.value = true
  try {
    const host = process.client ? window.location.hostname : '127.0.0.1'
    const res = await $fetch<any>(`http://${host}:8000/api/v1/chat/conversations/${convId.value}/messages/`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${authStore.token}`,
        'Content-Type': 'application/json'
      },
      body: { 
        content: text,
        message: text
      }
    })

    if (res?.success) {
      newMessage.value = ''
      await chatStore.fetchMessages(convId.value, true)
      scrollToBottom()
    }
  } catch (err: any) {
    alert(err?.data?.message || 'تعذر إرسال الرسالة')
  } finally {
    sending.value = false
  }
}

onMounted(async () => {
  if (!authStore.isLoggedIn) {
    return router.push('/auth/login')
  }

  // تحميل قائمة المحادثات للحصول على تفاصيل الطرف الآخر وكارت الإعلان
  await chatStore.fetchConversations()
  
  if (convId.value) {
    loadingMessages.value = true
    await chatStore.fetchMessages(convId.value, false)
    loadingMessages.value = false
    chatStore.startPolling(convId.value)
  }
  scrollToBottom()
})

onUnmounted(() => {
  chatStore.stopPolling()
})

watch(() => chatStore.activeMessages.length, () => {
  scrollToBottom()
})
</script>
