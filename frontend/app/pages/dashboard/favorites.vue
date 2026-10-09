<template>
  <div class="space-y-4">
    <div class="flex items-center justify-between">
      <h1 class="text-xl font-bold text-gray-900">إعلاناتي المفضلة</h1>
      <span class="text-xs font-semibold bg-red-50 text-red-600 px-2.5 py-1 rounded-full">
        {{ favStore.favoriteListings.length }} إعلان
      </span>
    </div>

    <div v-if="favStore.loading" class="grid grid-cols-2 md:grid-cols-3 gap-4">
      <div v-for="i in 4" :key="i" class="h-48 bg-gray-100 rounded-2xl animate-pulse"></div>
    </div>

    <div
      v-else-if="!favStore.favoriteListings.length"
      class="bg-white p-8 rounded-2xl border border-gray-100 shadow-sm flex flex-col items-center justify-center text-center py-16"
    >
      <Icon name="lucide:heart-off" class="w-14 h-14 text-gray-300 mb-3" />
      <h3 class="font-bold text-gray-800 text-base mb-1">قائمة المفضلة فارغة</h3>
      <p class="text-xs text-gray-400 mb-4">احفظ الإعلانات التي تهمك للرجوع إليها في أي وقت</p>
      <BaseButton to="/" variant="outline" size="sm">تصفح السوق</BaseButton>
    </div>

    <div v-else class="grid grid-cols-2 md:grid-cols-3 gap-4">
      <div
        v-for="item in favStore.favoriteListings"
        :key="item.id"
        class="bg-white rounded-2xl border border-gray-100 overflow-hidden shadow-sm flex flex-col justify-between"
      >
        <div>
          <div class="aspect-[4/3] bg-gray-100 relative">
            <img @error="$event.target.src = '/placeholder.svg'" :src="item.image || 'https://via.placeholder.com/300'" class="w-full h-full object-cover" />
            <button
              @click="favStore.toggleFavorite(item)"
              class="absolute top-2 left-2 w-8 h-8 rounded-full bg-white/90 text-red-500 flex items-center justify-center shadow-sm"
            >
              <Icon name="lucide:heart" class="w-4 h-4 fill-current" />
            </button>
          </div>
          <div class="p-3">
            <NuxtLink :to="`/listing/${item.slug}`" class="font-bold text-gray-800 text-sm truncate block hover:text-primary-600">
              {{ item.title }}
            </NuxtLink>
            <p class="text-primary-600 font-extrabold text-sm mt-1">
              {{ Number(item.price).toLocaleString('ar-EG') }} ج.م
            </p>
            <p class="text-[11px] text-gray-400 mt-1 flex items-center gap-1">
              <Icon name="lucide:map-pin" class="w-3 h-3" /> {{ item.location }}
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const favStore = useFavoritesStore()

onMounted(() => {
  favStore.fetchFavorites()
})

useHead({ title: 'المفضلة | سوقنا' })
</script>
