<template>
  <div class="space-y-8">

    <!-- Hero & Search Mobile -->
    <div class="bg-primary-600 rounded-2xl p-6 text-white text-center md:hidden relative overflow-hidden shadow-lg">
      <div class="absolute inset-0 opacity-10 bg-[url('https://www.transparenttextures.com/patterns/cubes.png')]"></div>
      <div class="relative z-10">
        <h1 class="text-2xl font-bold mb-2">دور على أي حاجة</h1>
        <p class="text-primary-100 text-sm mb-5">أكبر سوق مفتوح في مصر بين إيديك</p>
        <div class="relative w-full text-gray-900 shadow-xl rounded-xl">
          <input
            @keyup.enter="$router.push(`/search?q=${($event.target as HTMLInputElement).value}`)"
            type="text"
            placeholder="عربية، شقة، موبايل..."
            class="w-full bg-white border-0 rounded-xl py-3.5 px-4 pe-12 focus:ring-2 focus:ring-primary-300 outline-none"
          />
          <div class="absolute end-3 top-3.5 text-primary-600">
            <Icon name="lucide:search" class="w-6 h-6" />
          </div>
        </div>
      </div>
    </div>

    <!-- Categories Section -->
    <section>
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-lg md:text-xl font-bold text-gray-900">تصفح الفئات</h2>
        <NuxtLink to="/categories" class="text-sm font-medium text-primary-600 hover:underline">عرض الكل</NuxtLink>
      </div>

      <div v-if="categoryStore.loading" class="grid grid-cols-4 md:grid-cols-8 gap-3">
        <div v-for="i in 8" :key="i" class="animate-pulse flex flex-col gap-2 items-center">
          <div class="w-14 h-14 bg-gray-200 rounded-full"></div>
          <div class="w-12 h-3 bg-gray-200 rounded"></div>
        </div>
      </div>

      <div v-else class="grid grid-cols-4 md:grid-cols-8 gap-3">
        <DomainCategoryCard v-for="cat in categoryStore.categories" :key="cat.id" :category="cat" />
      </div>
    </section>

    <!-- Latest Listings Section -->
    <section>
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-lg md:text-xl font-bold text-gray-900">أحدث الإعلانات</h2>
      </div>

      <div v-if="listingStore.loading" class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        <div v-for="i in 4" :key="i" class="bg-white rounded-xl border border-gray-200 overflow-hidden animate-pulse">
          <div class="aspect-[4/3] bg-gray-200"></div>
          <div class="p-3 space-y-3">
            <div class="w-1/2 h-5 bg-gray-200 rounded"></div>
            <div class="w-full h-4 bg-gray-200 rounded"></div>
            <div class="w-3/4 h-4 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>

      <div v-else>
        <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          <DomainListingCard v-for="listing in listingStore.latestListings" :key="listing.id" :listing="listing" />
        </div>

        <BasePagination
          v-if="listingStore.pagination"
          :current-page="listingStore.pagination.current_page"
          :total-pages="listingStore.pagination.total_pages"
          :has-next="listingStore.pagination.has_next"
          :has-previous="listingStore.pagination.has_previous"
          @change="changePage"
        />
      </div>
    </section>

  </div>
</template>

<script setup lang="ts">
useHead({ title: 'الرئيسية' })

const categoryStore = useCategoryStore()
const listingStore = useListingStore()

onMounted(() => {
  categoryStore.fetchCategories()
  listingStore.fetchLatest(1)
})

const changePage = (page: number) => {
  listingStore.fetchLatest(page)
  window.scrollTo({ top: 400, behavior: 'smooth' })
}
</script>
