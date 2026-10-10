<template>
  <div class="max-w-6xl mx-auto space-y-6">
    <!-- حالة التحميل -->
    <div v-if="pending" class="animate-pulse space-y-6">
      <div class="h-24 bg-gray-200 rounded-2xl"></div>
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div v-for="i in 4" :key="i" class="h-48 bg-gray-200 rounded-xl"></div>
      </div>
    </div>

    <!-- حالة الخطأ -->
    <div v-else-if="error || !data?.data?.category" class="text-center py-20 bg-white rounded-2xl border border-gray-100 shadow-sm">
      <Icon name="lucide:folder-x" class="w-16 h-16 text-gray-300 mx-auto mb-4" />
      <h2 class="text-2xl font-bold text-gray-900 mb-2">القسم غير موجود</h2>
      <p class="text-gray-500 mb-6">يبدو أنك تبحث عن قسم تم حذفه أو غير متوفر.</p>
      <BaseButton to="/categories">تصفح كل الأقسام</BaseButton>
    </div>

    <!-- عرض البيانات -->
    <div v-else class="space-y-6">
      <!-- هيدر القسم -->
      <div class="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm flex items-center justify-between">
        <div class="flex items-center gap-4">
          <div class="w-14 h-14 bg-primary-50 text-primary-600 rounded-full flex items-center justify-center shrink-0">
            <Icon :name="data.data.category.icon || 'lucide:tag'" class="w-7 h-7" />
          </div>
          <div>
            <h1 class="text-2xl font-bold text-gray-900">{{ data.data.category.name }}</h1>
            <p class="text-gray-500 text-sm">
              {{ data.pagination?.total_count ?? (data.data.listings ? data.data.listings.length : 0) }} إعلان متاح
            </p>
          </div>
        </div>
        <BaseButton variant="outline" @click="$router.push(`/search?category=${data.data.category.id}`)">
          <Icon name="lucide:sliders-horizontal" class="w-4 h-4 me-2" /> فلاتر متقدمة
        </BaseButton>
      </div>

      <!-- الإعلانات -->
      <div v-if="!data.data.listings || data.data.listings.length === 0" class="text-center py-16 bg-white rounded-2xl border border-gray-100 shadow-sm">
        <Icon name="lucide:package-open" class="w-12 h-12 text-gray-300 mx-auto mb-3" />
        <h3 class="text-lg font-bold text-gray-900">لا توجد إعلانات حالياً</h3>
        <p class="text-gray-500 text-sm">كن أول من ينشر إعلاناً في هذا القسم!</p>
        <BaseButton to="/sell" class="mt-4">أضف إعلانك</BaseButton>
      </div>

      <div v-else class="space-y-6">
        <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          <DomainListingCard v-for="listing in data.data.listings" :key="listing.id" :listing="listing" />
        </div>

        <BasePagination
          v-if="data.pagination"
          :current-page="data.pagination.current_page"
          :total-pages="data.pagination.total_pages"
          :has-next="data.pagination.has_next"
          :has-previous="data.pagination.has_previous"
          @change="changePage"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const route = useRoute()
const rawSlug = route.params.slug as string
const decodedSlug = computed(() => decodeURIComponent(rawSlug))
const currentPage = ref(1)

const pageSize = computed(() => {
  if (typeof window !== 'undefined' && window.innerWidth < 768) {
    return 8
  }
  return 16
})

const { data, pending, error } = await useAsyncData(
  `category-${rawSlug}-${currentPage.value}`,
  async () => {
    const api = useApi()
    return await api(`/category-listings/${encodeURIComponent(decodedSlug.value)}/`, {
      query: {
        page: currentPage.value,
        page_size: pageSize.value
      }
    })
  },
  {
    watch: [currentPage]
  }
)

const changePage = (newPage: number) => {
  currentPage.value = newPage
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

useHead({
  title: computed(() => data.value?.data?.category?.name ? `${data.value.data.category.name} | سوقنا` : 'قسم الإعلانات')
})
</script>
