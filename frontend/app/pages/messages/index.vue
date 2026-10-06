<template>
  <div class="max-w-6xl mx-auto h-[calc(100vh-140px)] flex flex-col md:flex-row gap-4 pb-4">
    <!-- قائمة المحادثات (تظهر في الموبايل إلا إذا تم فتح محادثة بعينها) -->
    <div
      class="w-full md:w-1/3 bg-white rounded-2xl border border-gray-100 shadow-sm flex flex-col overflow-hidden"
      v-show="!activeConvId || isDesktop"
    >
      <div class="p-4 border-b border-gray-100 flex items-center justify-between">
        <h1 class="text-xl font-bold text-gray-900">المحادثات</h1>
        <button @click="chatStore.fetchConversations()" class="text-gray-400 hover:text-primary-600 transition">
          <Icon name="lucide:rotate-cw" class="w-5 h-5" :class="{ 'animate-spin': chatStore.loading }" />
        </button>
      </div>

      <div class="flex-1 overflow-y-auto divide-y divide-gray-50">
        <!-- إذا لم يسجل دخوله -->
        <div v-if="!authStore.isLoggedIn" class="p-8 text-center text-gray-500">
          <Icon name="lucide:user-x" class="w-12 h-12 mx-auto mb-3 text-gray-300" />
          <p class="font-semibold text-gray-800 mb-1">يجب تسجيل الدخول</p>
          <p class="text-xs mb-4">سجل دخولك لتتمكن من مراسلة البائعين</p>
          <BaseButton to="/auth/login" size="sm">تسجيل الدخول</BaseButton>
        </div>

        <!-- جاري التحميل -->
        <div v-else-if="chatStore.loading && !chatStore.conversations.length" class="p-8 text-center text-gray-400">
          <Icon name="lucide:loader-2" class="w-8 h-8 mx-auto mb-2 animate-spin text-primary-600" />
          <p class="text-sm">جاري تحميل المحادثات...</p>
        </div>

        <!-- لا توجد محادثات -->
        <div v-else-if="!chatStore.conversations.length" class="p-8 text-center text-gray-400">
          <Icon name="lucide:message-square-off" class="w-12 h-12 mx-auto mb-3 text-gray-300" />
          <p class="font-semibold text-gray-700 mb-1">لا توجد محادثات حالياً</p>
          <p class="text-xs mb-4">ابدأ محادثة مع أي بائع من صفحة الإعلان</p>
          <BaseButton to="/" variant="outline" size="sm">تصفح الإعلانات</BaseButton>
        </div>

        <!-- قائمة المحادثات النشطة -->
        <div
          v-else
          v-for="conv in chatStore.conversations"
          :key="conv.id"
          @click="selectConversation(conv.id)"
          class="p-4 flex items-center gap-3 cursor-pointer hover:bg-gray-50 transition"
          :class="{ 'bg-primary-50/50 border-r-4 border-primary-600': activeConvId === conv.id }"
        >
          <div class="relative shrink-0">
            <div class="w-12 h-12 rounded-full bg-primary-100 text-primary-700 flex items-center justify-center font-bold">
              {{ conv.otherUser?.name?.charAt(0) || 'م' }}
            </div>
            <span v-if="conv.unreadCount > 0" class="absolute -top-1 -right-1 bg-red-500 text-white text-xs px-1.5 py-0.5 rounded-full">
              {{ conv.unreadCount }}
            </span>
          </div>

          <div class="flex-1 min-w-0">
            <div class="flex items-center justify-between mb-1">
              <h3 class="font-semibold text-gray-900 truncate text-sm">{{ conv.otherUser?.name }}</h3>
              <span class="text-xs text-primary-600 font-bold">{{ conv.listingPrice }} ج.م</span>
            </div>
            <p class="text-xs text-gray-500 truncate mb-1">{{ conv.listingTitle }}</p>
            <p class="text-xs text-gray-400 truncate">{{ conv.lastMessage }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- نافذة المحادثة المفتوحة -->
    <div
      class="flex-1 bg-white rounded-2xl border border-gray-100 shadow-sm flex flex-col overflow-hidden"
      v-show="activeConvId || isDesktop"
    >
      <template v-if="activeConv">
        <!-- شريط المحادثة العلوي -->
        <div class="p-4 border-b border-gray-100 flex items-center justify-between bg-gray-50/50">
          <div class="flex items-center gap-3">
            <button @click="backToList" class="md:hidden text-gray-500 hover:text-gray-800 p-1">
              <Icon name="lucide:arrow-right" class="w-6 h-6" />
            </button>
            <div class="w-10 h-10 rounded-full bg-primary-100 text-primary-700 flex items-center justify-center font-bold">
              {{ activeConv.otherUser?.name?.charAt(0) || 'م' }}
            </div>
            <div>
              <h2 class="font-bold text-gray-900 text-sm md:text-base">{{ activeConv.otherUser?.name }}</h2>
              <p class="text-xs text-gray-500 truncate max-w-[180px] md:max-w-md">{{ activeConv.listingTitle }}</p>
            </div>
          </div>

          <div class="text-xs font-semibold bg-primary-50 text-primary-700 px-3 py-1 rounded-full">
            {{ activeConv.listingPrice }} ج.م
          </div>
        </div>

        <!-- منطقة الرسائل -->
        <div ref="messagesBox" class="flex-1 p-4 overflow-y-auto space-y-3 bg-gray-50/30">
          <div
            v-for="msg in chatStore.activeMessages"
            :key="msg.id"
            class="flex flex-col"
            :class="msg.senderId === chatStore.myId ? 'items-end' : 'items-start'"
          >
            <div
              class="max-w-[80%] md:max-w-[70%] rounded-2xl px-4 py-2.5 text-sm shadow-sm"
              :class="msg.senderId === chatStore.myId
                ? 'bg-primary-600 text-white rounded-br-none'
                : 'bg-white border border-gray-200 text-gray-800 rounded-bl-none'"
            >
              <p class="break-words leading-relaxed">{{ msg.text }}</p>
            </div>
            <span class="text-[10px] text-gray-400 mt-1 px-1">
              {{ msg.createdAt }}
            </span>
          </div>
        </div>

        <!-- حقل إرسال الرسالة -->
        <form @submit.prevent="handleSend" class="p-3 border-t border-gray-100 bg-white flex items-center gap-2">
          <input
            v-model="messageText"
            type="text"
            placeholder="اكتب رسالتك هنا..."
            class="flex-1 bg-gray-100 text-gray-800 text-sm rounded-xl px-4 py-3 outline-none focus:ring-2 focus:ring-primary-500"
            :disabled="chatStore.sending"
          />
          <button
            type="submit"
            :disabled="!messageText.trim() || chatStore.sending"
            class="bg-primary-600 text-white p-3 rounded-xl hover:bg-primary-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Icon name="lucide:send" class="w-5 h-5 rtl:rotate-180" />
          </button>
        </form>
      </template>

      <!-- شاشة خالية للديسكتوب فقط -->
      <div v-else class="flex-1 flex flex-col items-center justify-center text-gray-400 p-8">
        <Icon name="lucide:messages-square" class="w-16 h-16 text-gray-300 mb-3" />
        <h3 class="text-base font-semibold text-gray-600">اختر محادثة لبدء المراسلة</h3>
        <p class="text-xs text-gray-400 mt-1">تصلك كل التحديثات والرسائل بشكل فوري</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
useHead({ title: 'المحادثات | سوقنا' })

const authStore = useAuthStore()
const chatStore = useChatStore()
const route = useRoute()
const messageText = ref('')
const messagesBox = ref<HTMLElement | null>(null)

const { width } = useWindowSize()
const isDesktop = computed(() => width.value >= 768)

const activeConvId = computed(() => chatStore.activeConversationId)
const activeConv = computed(() => chatStore.conversations.find(c => c.id === activeConvId.value))

function scrollToBottom() {
  nextTick(() => {
    if (messagesBox.value) {
      messagesBox.value.scrollTop = messagesBox.value.scrollHeight
    }
  })
}

watch(() => chatStore.activeMessages.length, () => {
  scrollToBottom()
})

function selectConversation(id: number) {
  chatStore.startPolling(id)
  scrollToBottom()
}

function backToList() {
  chatStore.stopPolling()
}

async function handleSend() {
  if (!messageText.value.trim()) return
  const text = messageText.value
  messageText.value = ''
  await chatStore.sendMessage(text)
  scrollToBottom()
}

onMounted(() => {
  if (authStore.isLoggedIn) {
    chatStore.fetchConversations()
  }
  if (route.query.conversationId) {
    const id = Number(route.query.conversationId)
    if (id) selectConversation(id)
  }
})

onUnmounted(() => {
  chatStore.stopPolling()
})
</script>
