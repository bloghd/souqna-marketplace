<template>
  <div class="max-w-6xl mx-auto space-y-6">
    <div class="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4 mb-6">
      <div class="w-12 h-12 bg-primary-50 text-primary-600 rounded-full flex items-center justify-center shrink-0">
        <Icon name="lucide:layout-grid" class="w-6 h-6" />
      </div>
      <div>
        <h1 class="text-2xl font-bold text-gray-900">جميع الأقسام</h1>
        <p class="text-gray-500 text-sm">تصفح جميع فئات المنتجات والخدمات المتاحة في سوقنا</p>
      </div>
    </div>

    <div v-if="categoryStore.loading" class="grid grid-cols-3 md:grid-cols-6 lg:grid-cols-8 gap-4">
      <div v-for="i in 8" :key="i" class="animate-pulse flex flex-col items-center gap-2">
        <div class="w-16 h-16 bg-gray-200 rounded-full"></div>
        <div class="w-14 h-3 bg-gray-200 rounded"></div>
      </div>
    </div>

    <div v-else class="grid grid-cols-3 md:grid-cols-6 lg:grid-cols-8 gap-4">
      <DomainCategoryCard v-for="cat in categoryStore.categories" :key="cat.id" :category="cat" />
    </div>
  </div>
</template>

<script setup lang="ts">
useHead({ title: 'جميع الفئات' })
const categoryStore = useCategoryStore()

onMounted(() => {
  if (!categoryStore.categories.length) {
    categoryStore.fetchCategories()
  }
})
</script>
