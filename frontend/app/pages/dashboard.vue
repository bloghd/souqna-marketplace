<template>
  <div class="max-w-6xl mx-auto flex flex-col md:flex-row gap-6">
    
    <!-- القائمة الجانبية / التبويبات -->
    <aside class="w-full md:w-64 shrink-0">
      <div class="bg-white rounded-2xl border border-gray-100 p-4 shadow-sm md:sticky md:top-20">
        
        <div class="flex items-center gap-3 mb-4 md:mb-6 p-2">
          <img :src="authStore.user?.avatar || `https://ui-avatars.com/api/?name=${authStore.user?.name}&background=10b981&color=fff`" class="w-12 h-12 rounded-full border border-gray-200" />
          <div class="overflow-hidden">
            <h2 class="font-bold text-gray-900 truncate">{{ authStore.user?.name }}</h2>
            <p class="text-xs text-gray-500 truncate">{{ authStore.user?.email }}</p>
          </div>
        </div>
        
        <nav class="flex md:flex-col gap-2 overflow-x-auto hide-scrollbar pb-2 md:pb-0">
          <NuxtLink to="/dashboard" exact-active-class="bg-primary-50 text-primary-700" class="flex items-center gap-2 px-4 py-2.5 rounded-xl text-gray-600 hover:bg-gray-50 shrink-0 transition-colors">
            <Icon name="lucide:layout-dashboard" class="w-5 h-5" /> نظرة عامة
          </NuxtLink>
          <NuxtLink to="/dashboard/favorites" exact-active-class="bg-primary-50 text-primary-700" class="flex items-center gap-2 px-4 py-2.5 rounded-xl text-gray-600 hover:bg-gray-50 shrink-0 transition-colors">
            <Icon name="lucide:heart" class="w-5 h-5" /> المفضلة
            <span v-if="favoritesStore.favorites?.length" class="bg-red-100 text-red-600 text-[10px] font-bold px-1.5 py-0.5 rounded-full ms-auto">{{ favoritesStore.favorites?.length || 0 }}</span>
          </NuxtLink>
          <NuxtLink to="/dashboard/settings" exact-active-class="bg-primary-50 text-primary-700" class="flex items-center gap-2 px-4 py-2.5 rounded-xl text-gray-600 hover:bg-gray-50 shrink-0 transition-colors">
            <Icon name="lucide:settings" class="w-5 h-5" /> إعدادات الحساب
          </NuxtLink>
          <button @click="authStore.logout()" class="flex items-center gap-2 px-4 py-2.5 rounded-xl text-red-600 hover:bg-red-50 shrink-0 transition-colors md:mt-4 text-start w-full">
            <Icon name="lucide:log-out" class="w-5 h-5" /> تسجيل خروج
          </button>
        </nav>
      </div>
    </aside>
    
    <!-- محتوى الصفحات الفرعية -->
    <main class="flex-1">
      <NuxtPage />
    </main>

  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: ['auth'] })
useHead({ title: 'حسابي' })

const authStore = useAuthStore()
const favoritesStore = useFavoritesStore()
</script>

<style scoped>
.hide-scrollbar::-webkit-scrollbar { display: none; }
.hide-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
</style>
