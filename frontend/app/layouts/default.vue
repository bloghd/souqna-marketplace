<template>
  <div class="min-h-screen flex flex-col bg-gray-50">
    <!-- حاوية التنبيهات والإشعارات العامة -->
    <BaseToastContainer />

    <header class="bg-white shadow-sm sticky top-0 z-50">
      <div class="container mx-auto px-4 h-16 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <NuxtLink to="/" class="flex items-center gap-2">
            <Icon name="lucide:shopping-bag" class="w-8 h-8 text-primary-600" />
            <span class="text-xl font-bold text-primary-600">سوقنا</span>
          </NuxtLink>
        </div>

        <!-- جرس الإشعارات للموبايل بجانب زر البحث/الهيدر -->
        <div class="md:hidden flex items-center gap-2" v-if="authStore.isLoggedIn">
          <DomainNotificationDropdown />
        </div>

        <!-- حقل البحث السريع (Desktop) -->
        <div class="hidden md:flex flex-1 max-w-2xl mx-8 relative">
          <input 
            type="text" 
            placeholder="ابحث عن سيارات، عقارات، موبايلات..." 
            class="w-full bg-gray-100 border border-transparent rounded-full py-2.5 px-5 pe-12 focus:bg-white focus:border-primary-500 focus:ring-2 focus:ring-primary-200 outline-none transition-all" 
          />
          <button class="absolute end-1 top-1 bottom-1 px-3 bg-primary-600 text-white rounded-full hover:bg-primary-700 transition-colors">
            <Icon name="lucide:search" class="w-5 h-5" />
          </button>
        </div>

        <!-- أزرار الإجراءات والمستخدم (Desktop) -->
        <div class="hidden md:flex items-center gap-3">
          <BaseButton v-if="!authStore.isLoggedIn" variant="ghost" to="/auth/login">
            <Icon name="lucide:user" class="w-5 h-5 me-1" />
            دخول / تسجيل
          </BaseButton>

          <template v-else>
            <!-- جرس الإشعارات (Desktop) -->
            <DomainNotificationDropdown />

            <!-- رابط المحادثات في الديسكتوب مع شارة العداد -->
            <NuxtLink 
              to="/messages" 
              class="relative p-2 text-gray-600 hover:text-primary-600 hover:bg-gray-100 rounded-xl transition"
              title="المحادثات"
            >
              <Icon name="lucide:message-square" class="w-5 h-5" />
              <span
                v-if="chatStore.totalUnreadCount > 0"
                class="absolute -top-1 -end-1 bg-red-500 text-white text-[10px] font-bold px-1.5 py-0.2 rounded-full min-w-[18px] text-center shadow animate-pulse"
              >
                {{ chatStore.totalUnreadCount > 99 ? '99+' : chatStore.totalUnreadCount }}
              </span>
            </NuxtLink>

            <!-- زر الإدارة للمشرف -->
            <NuxtLink v-if="authStore.user?.isAdmin" to="/admin" class="flex items-center gap-1.5 text-xs font-bold text-amber-600 bg-amber-50 hover:bg-amber-100 border border-amber-200 px-3 py-1.5 rounded-lg transition-colors">
              <Icon name="lucide:shield-check" class="w-4 h-4 text-amber-600" />
              <span>لوحة الإدارة</span>
            </NuxtLink>

            <NuxtLink to="/dashboard" class="flex items-center gap-2 text-gray-700 hover:text-primary-600 px-3 py-2 rounded-lg hover:bg-gray-50 transition-colors">
              <img :src="authStore.user?.avatar || `https://ui-avatars.com/api/?name=${authStore.user?.name || 'U'}&background=10b981&color=fff`" class="w-8 h-8 rounded-full" />
              <span class="font-medium text-sm">{{ authStore.user?.name?.split(" ")[0] || "حسابي" }}</span>
            </NuxtLink>
          </template>

          <BaseButton to="/sell">
            <Icon name="lucide:plus-circle" class="w-5 h-5 me-1.5" />
            أضف إعلانك
          </BaseButton>
        </div>
      </div>
    </header>

    <main class="flex-1 container mx-auto px-4 py-6 pb-24 md:pb-8">
      <slot />
    </main>

    <!-- شريط التنقل السفلي للهواتف الذكية (Mobile Bottom Navigation) -->
    <nav v-if="!$route.path.startsWith('/listing')" class="md:hidden fixed bottom-0 w-full bg-white border-t border-gray-200 flex justify-around p-2 z-50 pb-safe shadow-[0_-4px_10px_rgba(0,0,0,0.03)]">
      <NuxtLink to="/" class="flex flex-col items-center p-1" exact-active-class="text-primary-600">
        <Icon name="lucide:home" class="w-6 h-6" />
        <span class="text-[10px] mt-1 font-medium">الرئيسية</span>
      </NuxtLink>
      <NuxtLink to="/search" class="flex flex-col items-center p-1 text-gray-500 hover:text-primary-600" active-class="text-primary-600">
        <Icon name="lucide:search" class="w-6 h-6" />
        <span class="text-[10px] mt-1 font-medium">بحث</span>
      </NuxtLink>
      <NuxtLink to="/sell" class="flex flex-col items-center relative -top-6">
        <div class="bg-primary-600 rounded-full p-3.5 shadow-lg shadow-primary-500/30 text-white active:scale-95 transition-transform">
          <Icon name="lucide:plus" class="w-7 h-7" />
        </div>
      </NuxtLink>
      <NuxtLink to="/messages" class="flex flex-col items-center p-1 text-gray-500 hover:text-primary-600 relative" active-class="text-primary-600">
        <div class="relative">
          <Icon name="lucide:message-square" class="w-6 h-6" />
          <span
            v-if="chatStore.totalUnreadCount > 0"
            class="absolute -top-1.5 -end-2.5 bg-red-500 text-white text-[10px] font-bold px-1.5 py-0.2 rounded-full min-w-[18px] text-center shadow-sm animate-pulse"
          >
            {{ chatStore.totalUnreadCount > 99 ? '99+' : chatStore.totalUnreadCount }}
          </span>
        </div>
        <span class="text-[10px] mt-1 font-medium">محادثات</span>
      </NuxtLink>
      <NuxtLink :to="authStore.isLoggedIn ? '/dashboard' : '/auth/login'" class="flex flex-col items-center p-1 text-gray-500 hover:text-primary-600" active-class="text-primary-600">
        <img v-if="authStore.isLoggedIn" :src="authStore.user?.avatar || `https://ui-avatars.com/api/?name=${authStore.user?.name || 'U'}&background=10b981&color=fff`" class="w-6 h-6 rounded-full" />
        <Icon v-else name="lucide:user" class="w-6 h-6" />
        <span class="text-[10px] mt-1 font-medium">حسابي</span>
      </NuxtLink>
    </nav>
  </div>
</template>

<script setup lang="ts">
const authStore = useAuthStore()
const chatStore = useChatStore()
const favStore = useFavoritesStore()

onMounted(() => {
  if (authStore.isLoggedIn) {
    chatStore.startGlobalUnreadPolling()
    favStore.fetchFavorites()
  }
})

watch(() => authStore.isLoggedIn, (logged) => {
  if (logged) {
    chatStore.startGlobalUnreadPolling()
    favStore.fetchFavorites()
  } else {
    chatStore.stopGlobalUnreadPolling()
  }
})

onUnmounted(() => {
  chatStore.stopGlobalUnreadPolling()
})
</script>
