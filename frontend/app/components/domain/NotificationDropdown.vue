<template>
  <div class="relative" ref="dropdownRef">
    <!-- زر الجرس مع الشارة -->
    <button
      type="button"
      @click="toggleDropdown"
      class="relative p-2 text-gray-700 hover:text-emerald-600 transition rounded-full hover:bg-gray-100 focus:outline-none"
      title="الإشعارات"
    >
      <Icon name="lucide:bell" class="w-5 h-5 sm:w-6 sm:h-6" />
      <span
        v-if="notifStore.unreadCount > 0"
        class="absolute top-1 start-1 flex items-center justify-center min-w-[18px] h-[18px] px-1 text-[10px] font-black text-white bg-rose-500 rounded-full border-2 border-white animate-pulse"
      >
        {{ notifStore.unreadCount > 99 ? '99+' : notifStore.unreadCount }}
      </span>
    </button>

    <!-- القائمة المنسدلة -->
    <transition
      enter-active-class="transition duration-150 ease-out"
      enter-from-class="transform scale-95 opacity-0"
      enter-to-class="transform scale-100 opacity-100"
      leave-active-class="transition duration-100 ease-in"
      leave-from-class="transform scale-100 opacity-100"
      leave-to-class="transform scale-95 opacity-0"
    >
      <div
        v-if="isOpen"
        class="absolute end-0 mt-2 w-80 sm:w-96 bg-white rounded-2xl shadow-xl border border-gray-100 z-50 overflow-hidden"
      >
        <!-- رأس القائمة -->
        <div class="px-4 py-3 bg-gray-50 border-b border-gray-100 flex items-center justify-between">
          <div class="flex items-center gap-2">
            <span class="font-bold text-gray-900 text-sm">الإشعارات</span>
            <span
              v-if="notifStore.unreadCount > 0"
              class="bg-emerald-100 text-emerald-800 text-[11px] font-bold px-2 py-0.5 rounded-full"
            >
              {{ notifStore.unreadCount }} جديدة
            </span>
          </div>
          <button
            v-if="notifStore.unreadCount > 0"
            @click="notifStore.markAllAsRead"
            class="text-xs text-emerald-600 hover:text-emerald-700 font-semibold"
          >
            تحديد الكل كمقروء
          </button>
        </div>

        <!-- محتوى الإشعارات -->
        <div class="max-h-[380px] overflow-y-auto divide-y divide-gray-50">
          <div v-if="notifStore.loading && notifStore.notifications.length === 0" class="py-10 text-center text-xs text-gray-400">
            جاري تحميل الإشعارات...
          </div>

          <div v-else-if="notifStore.notifications.length === 0" class="py-12 text-center">
            <Icon name="lucide:bell-off" class="w-10 h-10 text-gray-300 mx-auto mb-2" />
            <p class="text-xs text-gray-500 font-medium">لا توجد إشعارات حالياً</p>
          </div>

          <div
            v-for="item in notifStore.notifications"
            :key="item.id"
            @click="handleNotificationClick(item)"
            class="p-3.5 flex items-start gap-3 hover:bg-gray-50/80 cursor-pointer transition relative"
            :class="{ 'bg-emerald-50/30': !item.is_read }"
          >
            <!-- نقطة غير مقروء -->
            <span v-if="!item.is_read" class="w-2 h-2 rounded-full bg-emerald-500 mt-2 shrink-0"></span>
            <span v-else class="w-2 h-2 shrink-0"></span>

            <!-- أيقونة نوع الإشعار -->
            <div
              class="w-9 h-9 rounded-xl flex items-center justify-center shrink-0"
              :class="{
                'bg-rose-100 text-rose-600': item.verb === 'favorite',
                'bg-blue-100 text-blue-600': item.verb === 'message',
                'bg-amber-100 text-amber-700': item.verb === 'price_drop',
                'bg-gray-100 text-gray-600': item.verb === 'system'
              }"
            >
              <Icon v-if="item.verb === 'favorite'" name="lucide:heart" class="w-4 h-4 fill-rose-500" />
              <Icon v-else-if="item.verb === 'message'" name="lucide:message-circle" class="w-4 h-4" />
              <Icon v-else-if="item.verb === 'price_drop'" name="lucide:trending-down" class="w-4 h-4" />
              <Icon v-else name="lucide:bell" class="w-4 h-4" />
            </div>

            <!-- تفاصيل الإشعار -->
            <div class="flex-1 min-w-0">
              <div class="flex items-center justify-between gap-1 mb-0.5">
                <h4 class="text-xs font-bold text-gray-900 truncate">{{ item.title }}</h4>
                <span class="text-[10px] text-gray-400 shrink-0">{{ item.time_ago }}</span>
              </div>
              <p class="text-xs text-gray-600 line-clamp-2 leading-relaxed">
                {{ item.description }}
              </p>
            </div>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { useNotificationsStore, type NotificationItem } from '~/stores/notifications'

const notifStore = useNotificationsStore()
const router = useRouter()
const isOpen = ref(false)
const dropdownRef = ref<HTMLElement | null>(null)

function toggleDropdown() {
  isOpen.value = !isOpen.value
  if (isOpen.value) {
    notifStore.fetchNotifications()
  }
}

function handleNotificationClick(item: NotificationItem) {
  if (!item.is_read) {
    notifStore.markAsRead(item.id)
  }
  isOpen.value = false
  if (item.target_url) {
    router.push(item.target_url)
  }
}

// إغلاق القائمة عند النقر في أي مكان خارجها
function handleClickOutside(event: MouseEvent) {
  if (dropdownRef.value && !dropdownRef.value.contains(event.target as Node)) {
    isOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  notifStore.startPolling(30000) // فحص دوري كل 30 ثانية
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
  notifStore.stopPolling()
})
</script>
