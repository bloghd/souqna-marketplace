<template>
  <NuxtLink :to="`/listing/${listing.slug}`" class="group bg-white rounded-xl border border-gray-200 overflow-hidden hover:shadow-lg transition-all block relative">
    <div class="aspect-[4/3] w-full bg-gray-100 relative overflow-hidden">
      <img :src="listing.image" :alt="listing.title" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" loading="lazy" />
      
      <div class="absolute top-2 start-2 flex flex-col gap-1 z-10">
        <span v-if="listing.isPromoted" class="bg-amber-400 text-amber-950 text-[10px] font-bold px-2 py-0.5 rounded shadow-sm">مميز</span>
        <span v-if="listing.condition" class="bg-white/90 backdrop-blur-sm text-gray-700 text-[10px] font-medium px-2 py-0.5 rounded shadow-sm">{{ listing.condition }}</span>
      </div>

      <!-- الزر أصبح يستخدم دالة ذكية تتحقق من تسجيل الدخول -->
      <button @click.prevent="handleFavorite" class="absolute top-2 end-2 bg-white/80 backdrop-blur-sm p-1.5 rounded-full hover:bg-white transition-colors shadow-sm z-10">
        <Icon :name="favoriteStore.isFavorite(listing.id) ? 'mdi:cards-heart' : 'mdi:cards-heart-outline'" :class="favoriteStore.isFavorite(listing.id) ? 'text-red-500 w-5 h-5' : 'text-gray-500 w-5 h-5'" />
      </button>
    </div>

    <div class="p-3">
      <h3 class="font-bold text-lg text-primary-700 mb-1" dir="ltr" style="text-align: right;">
        {{ listing.price.toLocaleString('ar-EG') }} <span class="text-sm font-normal">{{ listing.currency }}</span>
      </h3>
      <h4 class="text-sm text-gray-800 line-clamp-2 leading-tight mb-3 h-10">{{ listing.title }}</h4>
      <div class="flex items-center justify-between text-xs text-gray-500">
        <div class="flex items-center gap-1 truncate max-w-[60%]">
          <Icon name="lucide:map-pin" class="w-3.5 h-3.5 shrink-0" />
          <span class="truncate">{{ listing.location }}</span>
        </div>
        <span class="shrink-0">{{ listing.createdAt }}</span>
      </div>
    </div>
  </NuxtLink>
</template>

<script setup lang="ts">
import type { Listing } from '~/types/models'
const props = defineProps<{ listing: Listing }>()
const favoriteStore = useFavoritesStore()
const authStore = useAuthStore()
const route = useRoute()
const router = useRouter()

const handleFavorite = () => {
  // إذا لم يكن مسجلاً، اطلب منه الدخول مع حفظ مساره الحالي ليعود إليه!
  if (!authStore.isLoggedIn) {
    router.push(`/auth/login?redirect=${encodeURIComponent(route.fullPath)}`)
    return
  }
  favoriteStore.toggleFavorite(props.listing)
}
</script>
