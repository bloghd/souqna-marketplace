<template>
  <div class="space-y-4 md:space-y-6 max-w-6xl mx-auto">

    <!-- شريط البحث السريع والترتيب -->
    <div class="bg-white p-3 md:p-4 rounded-2xl border border-gray-100 shadow-sm sticky top-16 md:top-20 z-40 flex items-center gap-2">
      <div class="relative flex-1">
        <input
          v-model="searchStore.filters.q"
          @keyup.enter="handleSearch"
          type="text"
          placeholder="عن ماذا تبحث؟ (مثال: ايفون، شقة، سيارة)..."
          class="w-full bg-gray-50 border border-transparent rounded-xl py-2.5 px-4 pe-10 focus:bg-white focus:border-primary-500 focus:ring-1 focus:ring-primary-500 outline-none transition-all text-sm md:text-base"
        />
        <button @click="handleSearch" class="absolute end-3 top-3 text-gray-400 hover:text-primary-600 transition">
          <Icon name="lucide:search" class="w-5 h-5" />
        </button>
      </div>

      <!-- قائمة الترتيب المنسدلة السريعة -->
      <div class="hidden sm:block">
        <select
          v-model="searchStore.filters.sort"
          @change="handleSearch"
          class="bg-gray-50 border border-gray-200 rounded-xl py-2.5 px-3 text-sm text-gray-700 outline-none focus:border-primary-500"
        >
          <option value="newest">الأحدث أولاً</option>
          <option value="price_asc">السعر: من الأقل للأعلى</option>
          <option value="price_desc">السعر: من الأعلى للأقل</option>
          <option value="oldest">الأقدم أولاً</option>
        </select>
      </div>

      <BaseButton @click="showFilters = !showFilters" variant="outline" class="shrink-0 !px-3 md:hidden">
        <Icon name="lucide:sliders-horizontal" class="w-5 h-5" />
      </BaseButton>
    </div>

    <div class="flex flex-col md:flex-row gap-6 items-start">

      <!-- لوحة الفلاتر المتقدمة (Sidebar) -->
      <aside v-show="showFilters || isDesktop" class="w-full md:w-64 bg-white p-4 rounded-2xl border border-gray-100 shadow-sm shrink-0">
        <div class="flex items-center justify-between mb-4 pb-2 border-b border-gray-100">
          <h3 class="font-bold text-gray-900 flex items-center gap-2">
            <Icon name="lucide:filter" class="w-4 h-4 text-primary-600" />
            تصفية النتائج
          </h3>
          <button @click="handleReset" class="text-xs text-red-500 hover:underline">مسح الكل</button>
        </div>

        <div class="space-y-5">
          <!-- الترتيب (على شاشات الموبايل) -->
          <div class="sm:hidden">
            <label class="block text-sm font-medium text-gray-700 mb-2">الترتيب</label>
            <select
              v-model="searchStore.filters.sort"
              @change="handleSearch"
              class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2 px-3 outline-none focus:border-primary-500 text-sm"
            >
              <option value="newest">الأحدث أولاً</option>
              <option value="price_asc">السعر: من الأقل للأعلى</option>
              <option value="price_desc">السعر: من الأعلى للأقل</option>
              <option value="oldest">الأقدم أولاً</option>
            </select>
          </div>

          <!-- الأقسام -->
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">القسم</label>
            <select
              v-model="searchStore.filters.category"
              @change="handleSearch"
              class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2 px-3 outline-none focus:border-primary-500 text-sm"
            >
              <option :value="null">جميع الأقسام</option>
              <option v-for="cat in categoryStore.categories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
            </select>
          </div>

          <!-- الموقع / المحافظة -->
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">الموقع / المدينة</label>
            <div class="relative">
              <input
                v-model="searchStore.filters.location"
                @keyup.enter="handleSearch"
                type="text"
                placeholder="الفيوم، القاهرة، الجيزة..."
                class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2 px-3 pe-8 outline-none focus:border-primary-500 text-sm"
              />
              <button @click="handleSearch" class="absolute end-2 top-2.5 text-gray-400 hover:text-primary-600">
                <Icon name="lucide:map-pin" class="w-4 h-4" />
              </button>
            </div>
          </div>

          <!-- السعر -->
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">السعر (ج.م)</label>
            <div class="flex items-center gap-2">
              <input
                v-model="searchStore.filters.minPrice"
                @change="handleSearch"
                type="number"
                placeholder="من"
                class="w-full bg-gray-50 border border-gray-200 rounded-lg py-1.5 px-2 outline-none focus:border-primary-500 text-sm"
              />
              <span class="text-gray-400">-</span>
              <input
                v-model="searchStore.filters.maxPrice"
                @change="handleSearch"
                type="number"
                placeholder="إلى"
                class="w-full bg-gray-50 border border-gray-200 rounded-lg py-1.5 px-2 outline-none focus:border-primary-500 text-sm"
              />
            </div>
          </div>

          <!-- الحالة -->
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">الحالة</label>
            <div class="grid grid-cols-3 gap-1.5">
              <button
                type="button"
                @click="setCondition('')"
                :class="searchStore.filters.condition === '' ? 'bg-primary-600 text-white font-bold' : 'bg-gray-100 text-gray-700 hover:bg-gray-200'"
                class="py-1.5 px-2 rounded-lg text-xs transition"
              >
                الكل
              </button>
              <button
                type="button"
                @click="setCondition('new')"
                :class="searchStore.filters.condition === 'new' ? 'bg-primary-600 text-white font-bold' : 'bg-gray-100 text-gray-700 hover:bg-gray-200'"
                class="py-1.5 px-2 rounded-lg text-xs transition"
              >
                جديد
              </button>
              <button
                type="button"
                @click="setCondition('used')"
                :class="searchStore.filters.condition === 'used' ? 'bg-primary-600 text-white font-bold' : 'bg-gray-100 text-gray-700 hover:bg-gray-200'"
                class="py-1.5 px-2 rounded-lg text-xs transition"
              >
                مستعمل
              </button>
            </div>
          </div>
        </div>
      </aside>

      <!-- شبكة النتائج -->
      <main class="flex-1 w-full">
        <div v-if="searchStore.loading" class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
           <div v-for="i in 4" :key="i" class="bg-white rounded-xl border border-gray-200 overflow-hidden animate-pulse">
             <div class="aspect-[4/3] bg-gray-200"></div>
             <div class="p-3 space-y-3">
               <div class="w-1/2 h-5 bg-gray-200 rounded"></div>
               <div class="w-full h-4 bg-gray-200 rounded"></div>
             </div>
           </div>
        </div>

        <div v-else-if="searchStore.results.length === 0" class="bg-white rounded-2xl border border-gray-100 p-10 text-center flex flex-col items-center justify-center">
          <div class="w-16 h-16 bg-gray-50 rounded-full flex items-center justify-center mb-4">
            <Icon name="lucide:search-x" class="w-8 h-8 text-gray-400" />
          </div>
          <h2 class="text-xl font-bold text-gray-900 mb-2">لم نجد أي نتائج</h2>
          <p class="text-gray-500 mb-6">حاول تغيير كلمات البحث أو تفريغ بعض الفلاتر.</p>
          <BaseButton @click="handleReset" variant="outline">مسح الفلاتر</BaseButton>
        </div>

        <div v-else>
          <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            <DomainListingCard v-for="listing in searchStore.results" :key="listing.id" :listing="listing" />
          </div>

          <BasePagination
            v-if="searchStore.pagination && searchStore.pagination.total_pages > 1"
            :current-page="searchStore.pagination.current_page"
            :total-pages="searchStore.pagination.total_pages"
            :has-next="searchStore.pagination.has_next"
            :has-previous="searchStore.pagination.has_previous"
            @change="handlePageChange"
          />
        </div>
      </main>

    </div>
  </div>
</template>

<script setup lang="ts">
useHead({ title: 'البحث المتقدم - سوقنا' })

const route = useRoute()
const router = useRouter()
const searchStore = useSearchStore()
const categoryStore = useCategoryStore()

const showFilters = ref(false)
const { width } = useWindowSize()
const isDesktop = computed(() => width.value >= 768)

// مزامنة الفلاتر مع الـ URL Query
function syncUrlParams() {
  const query: Record<string, string> = {}
  if (searchStore.filters.q) query.q = searchStore.filters.q
  if (searchStore.filters.category) query.category = String(searchStore.filters.category)
  if (searchStore.filters.condition) query.condition = searchStore.filters.condition
  if (searchStore.filters.minPrice) query.minPrice = searchStore.filters.minPrice
  if (searchStore.filters.maxPrice) query.maxPrice = searchStore.filters.maxPrice
  if (searchStore.filters.location) query.location = searchStore.filters.location
  if (searchStore.filters.sort && searchStore.filters.sort !== 'newest') query.sort = searchStore.filters.sort

  router.replace({ query })
}

// قراءة الفلاتر من الـ URL عند أول تحميل
function initFiltersFromUrl() {
  if (route.query.q) searchStore.filters.q = String(route.query.q)
  if (route.query.category) searchStore.filters.category = Number(route.query.category)
  if (route.query.condition) searchStore.filters.condition = String(route.query.condition)
  if (route.query.minPrice) searchStore.filters.minPrice = String(route.query.minPrice)
  if (route.query.maxPrice) searchStore.filters.maxPrice = String(route.query.maxPrice)
  if (route.query.location) searchStore.filters.location = String(route.query.location)
  if (route.query.sort) searchStore.filters.sort = String(route.query.sort)
}

function handleSearch() {
  syncUrlParams()
  searchStore.executeSearch(1)
}

function handlePageChange(page: number) {
  searchStore.executeSearch(page)
  if (typeof window !== 'undefined') {
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }
}

function handleReset() {
  searchStore.resetFilters()
  router.replace({ query: {} })
}

const setCondition = (cond: string) => {
  searchStore.filters.condition = cond
  handleSearch()
}

onMounted(() => {
  if (!categoryStore.categories.length) {
    categoryStore.fetchCategories()
  }
  initFiltersFromUrl()
  searchStore.executeSearch(1)
})
</script>
