<template>
  <div class="space-y-6">
    <!-- كروت الإحصائيات -->
    <div class="grid grid-cols-2 gap-4">
      <div class="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm text-center">
        <div class="w-12 h-12 bg-blue-50 text-blue-600 rounded-full flex items-center justify-center mx-auto mb-3">
          <Icon name="lucide:tag" class="w-6 h-6" />
        </div>
        <h3 class="text-2xl font-bold text-gray-900">{{ myListings.length }}</h3>
        <p class="text-sm text-gray-500 mt-1">إعلاناتي النشطة</p>
      </div>

      <NuxtLink to="/dashboard/favorites" class="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm text-center hover:border-red-200 transition">
        <div class="w-12 h-12 bg-red-50 text-red-600 rounded-full flex items-center justify-center mx-auto mb-3">
          <Icon name="lucide:heart" class="w-6 h-6" />
        </div>
        <h3 class="text-2xl font-bold text-gray-900">{{ favStore.favoriteListings.length }}</h3>
        <p class="text-sm text-gray-500 mt-1">المفضلة</p>
      </NuxtLink>
    </div>

    <!-- قسم إعلاناتي النشطة -->
    <div class="space-y-4">
      <div class="flex items-center justify-between">
        <h2 class="font-bold text-lg text-gray-900">إعلاناتي المعروضة</h2>
        <BaseButton to="/sell" size="sm">
          <Icon name="lucide:plus" class="w-4 h-4 me-1" /> أضف إعلان جديد
        </BaseButton>
      </div>

      <!-- حالة جاري التحميل -->
      <div v-if="loading" class="space-y-3">
        <div v-for="i in 2" :key="i" class="h-24 bg-gray-100 rounded-2xl animate-pulse"></div>
      </div>

      <!-- لا توجد إعلانات -->
      <div
        v-else-if="!myListings.length"
        class="bg-white p-8 rounded-2xl border border-gray-100 shadow-sm flex flex-col items-center justify-center text-center py-12"
      >
        <Icon name="lucide:inbox" class="w-12 h-12 text-gray-300 mb-3" />
        <p class="text-gray-500 mb-4 text-sm">لم تقم بنشر أي إعلانات بعد.</p>
        <BaseButton to="/sell" size="sm">أضف أول إعلان</BaseButton>
      </div>

      <!-- قائمة الإعلانات مع أزرار التحكم -->
      <div v-else class="space-y-3">
        <div
          v-for="item in myListings"
          :key="item.id"
          class="bg-white p-4 rounded-2xl border border-gray-100 shadow-sm flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4"
        >
          <div class="flex items-center gap-3 min-w-0">
            <img
              :src="item.image || 'https://via.placeholder.com/150'"
              class="w-16 h-16 rounded-xl object-cover shrink-0 border border-gray-100"
            />
            <div class="min-w-0">
              <NuxtLink :to="`/listing/${item.slug}`" class="font-bold text-gray-900 text-sm hover:text-primary-600 truncate block">
                {{ item.title }}
              </NuxtLink>
              <p class="text-primary-600 font-extrabold text-sm mt-0.5">
                {{ Number(item.price).toLocaleString('ar-EG') }} ج.م
              </p>
              <div class="flex items-center gap-3 text-xs text-gray-400 mt-1">
                <span>{{ item.location }}</span>
                <span>•</span>
                <span>{{ item.views || 0 }} مشاهدة</span>
              </div>
            </div>
          </div>

          <!-- أزرار الإجراءات (عرض / حذف) -->
          <div class="flex items-center gap-2 w-full sm:w-auto justify-end border-t sm:border-t-0 pt-3 sm:pt-0">
            <NuxtLink
              :to="`/listing/${item.slug}`"
              class="px-3 py-2 text-xs font-semibold rounded-xl bg-gray-50 hover:bg-gray-100 text-gray-700 transition flex items-center gap-1"
            >
              <Icon name="lucide:external-link" class="w-4 h-4" />
              عرض
            </NuxtLink>

            <NuxtLink
              :to="`/listing/edit/${item.id}`"
              class="px-3 py-2 text-xs font-semibold rounded-xl bg-blue-50 hover:bg-blue-100 text-blue-600 transition flex items-center gap-1"
            >
              <Icon name="lucide:edit-3" class="w-4 h-4" />
              تعديل
            </NuxtLink>

            <button
              @click="confirmDelete(item.id, item.title)"
              :disabled="deletingId === item.id"
              class="px-3 py-2 text-xs font-semibold rounded-xl bg-red-50 hover:bg-red-100 text-red-600 transition flex items-center gap-1 disabled:opacity-50"
            >
              <Icon name="lucide:trash-2" class="w-4 h-4" />
              <span>{{ deletingId === item.id ? 'جاري الحذف...' : 'حذف' }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const authStore = useAuthStore()
const favStore = useFavoritesStore()

const myListings = ref<any[]>([])
const loading = ref(true)
const deletingId = ref<number | null>(null)

async function fetchMyListings() {
  if (!authStore.isLoggedIn) return
  loading.value = true
  try {
    const res = await $fetch<{ success: boolean, data: any[] }>(`${getApiBaseUrl()}/listings/my-listings/`, {
      headers: {
        Authorization: `Bearer ${authStore.token}`
      }
    })
    if (res.success && res.data) {
      myListings.value = res.data
    }
  } catch (e) {
    console.error('Error fetching user listings:', e)
  } finally {
    loading.value = false
  }
}

async function confirmDelete(id: number, title: string) {
  const confirmed = confirm(`هل أنت متأكد من حذف الإعلان "${title}" نهائياً؟`)
  if (!confirmed) return

  deletingId.value = id
  try {
    const res = await $fetch<{ success: boolean }>(`${getApiBaseUrl()}/listings/${id}/delete/`, {
      method: 'DELETE',
      headers: {
        Authorization: `Bearer ${authStore.token}`
      }
    })
    if (res.success) {
      myListings.value = myListings.value.filter(item => item.id !== id)
      alert('تم حذف الإعلان بنجاح')
    }
  } catch (err: any) {
    alert(err?.data?.message || 'تعذر حذف الإعلان')
  } finally {
    deletingId.value = null
  }
}

onMounted(() => {
  fetchMyListings()
  favStore.fetchFavorites()
})
</script>
