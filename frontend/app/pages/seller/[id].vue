<template>
  <div class="max-w-2xl mx-auto space-y-6 pb-20 px-3 pt-3">
    <!-- كارت رأس صفحة البائع -->
    <div class="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm text-center">
      <div class="relative w-24 h-24 mx-auto mb-4">
        <img
          :src="sellerAvatar"
          class="w-full h-full rounded-full object-cover border-4 border-emerald-50 shadow-sm"
        />
      </div>

      <h1 class="text-xl font-bold text-gray-900">{{ seller?.name || 'مستخدم سوقنا' }}</h1>
      <p class="text-xs text-gray-400 mt-1">@{{ seller?.username || 'user' }}</p>

      <!-- تفاصيل الانضمام والتقييم -->
      <div class="flex items-center justify-center gap-2 text-xs font-medium text-gray-500 mt-4 flex-wrap">
        <div class="flex items-center gap-1.5 bg-gray-50 px-3 py-1.5 rounded-full border border-gray-100">
          <Icon name="lucide:calendar" class="w-4 h-4 text-gray-400" />
          <span>عضو منذ {{ formattedJoinDate }}</span>
        </div>

        <div class="flex items-center gap-1 bg-amber-50 text-amber-700 px-3 py-1.5 rounded-full border border-amber-200/60">
          <Icon name="lucide:star" class="w-4 h-4 fill-amber-400 text-amber-400" />
          <span class="font-bold">{{ seller?.avg_rating || 0 }}</span>
          <span class="text-amber-500">({{ seller?.total_reviews || 0 }} تقييم)</span>
        </div>

        <div class="flex items-center gap-1 bg-blue-50 text-blue-700 px-3 py-1.5 rounded-full border border-blue-100">
          <Icon name="lucide:package" class="w-4 h-4 text-blue-500" />
          <span>{{ pagination?.total_count || listings.length }} إعلان معروض</span>
        </div>
      </div>
    </div>

    <!-- التبويبات -->
    <div class="flex border-b border-gray-200">
      <button
        @click="activeTab = 'listings'"
        class="flex-1 py-3 text-sm font-bold border-b-2 transition"
        :class="activeTab === 'listings' ? 'border-emerald-600 text-emerald-600' : 'border-transparent text-gray-500 hover:text-gray-800'"
      >
        إعلانات البائع ({{ pagination?.total_count || listings.length }})
      </button>
      <button
        @click="activeTab = 'reviews'"
        class="flex-1 py-3 text-sm font-bold border-b-2 transition"
        :class="activeTab === 'reviews' ? 'border-emerald-600 text-emerald-600' : 'border-transparent text-gray-500 hover:text-gray-800'"
      >
        التقييمات والآراء ({{ reviews.length }})
      </button>
    </div>

    <!-- محتوى تبويب الإعلانات -->
    <div v-if="activeTab === 'listings'" class="space-y-4">
      <div v-if="loading" class="py-12 text-center text-gray-400">
        جاري تحميل الإعلانات...
      </div>

      <div v-else-if="listings.length === 0" class="bg-white p-12 rounded-3xl border border-gray-100 text-center">
        <Icon name="lucide:package-open" class="w-12 h-12 text-gray-300 mx-auto mb-3" />
        <p class="text-gray-500 text-sm">لا توجد إعلانات منشورة لهذا البائع</p>
      </div>

      <div v-else class="grid grid-cols-2 gap-3 sm:gap-4">
        <NuxtLink
          v-for="item in listings"
          :key="item.id"
          :to="`/listing/${item.slug}`"
          class="group bg-white rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition overflow-hidden flex flex-col relative"
        >
          <!-- شارة الحالة -->
          <div class="absolute top-2.5 start-2.5 z-10">
            <span
              v-if="item.status === 'sold'"
              class="bg-slate-900/90 backdrop-blur-sm text-white text-[10px] font-bold px-2 py-0.5 rounded shadow"
            >
              تم البيع
            </span>
            <span
              v-else-if="item.status === 'reserved'"
              class="bg-amber-600/90 backdrop-blur-sm text-white text-[10px] font-bold px-2 py-0.5 rounded shadow"
            >
              محجوز
            </span>
            <span
              v-else
              class="bg-emerald-600/90 backdrop-blur-sm text-white text-[10px] font-bold px-2 py-0.5 rounded shadow"
            >
              متاح
            </span>
          </div>

          <div class="aspect-square bg-gray-100 relative overflow-hidden">
            <img
              :src="item.image"
              :alt="item.title"
              class="w-full h-full object-cover group-hover:scale-105 transition duration-300"
              :class="{ 'grayscale contrast-75 opacity-70': item.status === 'sold' }"
            />
          </div>

          <div class="p-3 flex-1 flex flex-col justify-between">
            <div>
              <h3 class="font-bold text-gray-900 text-sm line-clamp-1 mb-1 group-hover:text-emerald-600 transition">
                {{ item.title }}
              </h3>
              <div class="text-sm font-black text-emerald-600 mb-1">
                {{ item.price }} {{ item.currency || 'ج.م' }}
              </div>
            </div>
            <div class="text-[11px] text-gray-400 flex items-center justify-between border-t border-gray-50 pt-2">
              <span>{{ item.location }}</span>
              <span>{{ item.createdAt }}</span>
            </div>
          </div>
        </NuxtLink>
      </div>

      <!-- ترقيم الصفحات -->
      <div v-if="pagination && pagination.total_pages > 1" class="pt-6 flex items-center justify-center gap-2">
        <button
          type="button"
          :disabled="!pagination.has_previous"
          @click="changePage(currentPage - 1)"
          class="px-3.5 py-1.5 text-xs font-bold rounded-xl border border-gray-200 bg-white hover:bg-gray-50 text-gray-700 disabled:opacity-40 disabled:cursor-not-allowed transition flex items-center gap-1"
        >
          <Icon name="lucide:chevron-right" class="w-3.5 h-3.5" />
          السابق
        </button>

        <span class="text-xs text-gray-500 font-semibold px-2">
          {{ currentPage }} / {{ pagination.total_pages }}
        </span>

        <button
          type="button"
          :disabled="!pagination.has_next"
          @click="changePage(currentPage + 1)"
          class="px-3.5 py-1.5 text-xs font-bold rounded-xl border border-gray-200 bg-white hover:bg-gray-50 text-gray-700 disabled:opacity-40 disabled:cursor-not-allowed transition flex items-center gap-1"
        >
          التالي
          <Icon name="lucide:chevron-left" class="w-3.5 h-3.5" />
        </button>
      </div>
    </div>

    <!-- محتوى تبويب التقييمات -->
    <div v-else-if="activeTab === 'reviews'" class="space-y-6">
      <!-- نموذج إضافة تقييم -->
      <div class="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm">
        <h3 class="text-sm font-bold text-gray-900 mb-3">أضف تقييمك للبائع</h3>
        <div class="flex items-center gap-1.5 mb-3">
          <button
            v-for="star in 5"
            :key="star"
            type="button"
            @click="newReview.rating = star"
            class="focus:outline-none transition p-0.5"
          >
            <Icon
              name="lucide:star"
              class="w-6 h-6"
              :class="star <= newReview.rating ? 'fill-amber-400 text-amber-400' : 'text-gray-300'"
            />
          </button>
          <span class="text-xs text-gray-400 mr-2 font-medium">{{ newReview.rating }} من 5</span>
        </div>

        <textarea
          v-model="newReview.comment"
          rows="3"
          placeholder="اكتب تجربتك مع البائع بكل أمانة..."
          class="w-full text-xs p-3 rounded-xl border border-gray-200 focus:outline-none focus:border-emerald-600 transition resize-none mb-3"
        ></textarea>

        <div class="flex justify-end">
          <button
            type="button"
            @click="submitReview"
            :disabled="submittingReview || !newReview.comment.trim()"
            class="bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold py-2 px-5 rounded-xl transition disabled:opacity-50"
          >
            {{ submittingReview ? 'جاري الإرسال...' : 'إرسال التقييم' }}
          </button>
        </div>
      </div>

      <!-- قائمة التقييمات -->
      <div v-if="reviews.length === 0" class="bg-white p-8 rounded-2xl border border-gray-100 text-center">
        <Icon name="lucide:message-square-off" class="w-10 h-10 text-gray-300 mx-auto mb-2" />
        <p class="text-gray-500 text-xs">لا توجد تقييمات لهذا البائع حتى الآن. كن أول من يقيّم!</p>
      </div>

      <div v-else class="space-y-3">
        <div
          v-for="rev in reviews"
          :key="rev.id"
          class="bg-white p-4 rounded-2xl border border-gray-100 shadow-sm space-y-2"
        >
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-2">
              <div class="w-8 h-8 rounded-full bg-emerald-100 text-emerald-800 font-bold flex items-center justify-center text-xs">
                {{ (rev.reviewer_name || rev.reviewer_username || 'م').charAt(0).toUpperCase() }}
              </div>
              <div>
                <div class="text-xs font-bold text-gray-900">{{ rev.reviewer_name || rev.reviewer_username }}</div>
                <div class="text-[10px] text-gray-400">{{ rev.created_at ? rev.created_at.slice(0, 10) : '' }}</div>
              </div>
            </div>

            <!-- عدد نجوم المراجع -->
            <div class="flex items-center">
              <Icon
                v-for="s in 5"
                :key="s"
                name="lucide:star"
                class="w-3.5 h-3.5"
                :class="s <= rev.rating ? 'fill-amber-400 text-amber-400' : 'text-gray-200'"
              />
            </div>
          </div>

          <p class="text-xs text-gray-600 leading-relaxed pr-10">
            {{ rev.comment }}
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const route = useRoute()
const authStore = useAuthStore()
const id = route.params.id

const activeTab = ref<'listings' | 'reviews'>('listings')
const loading = ref(true)
const currentPage = ref(1)

const seller = ref<any>(null)
const listings = ref<any[]>([])
const reviews = ref<any[]>([])
const pagination = ref<any>(null)

const sellerAvatar = computed(() => {
  if (seller.value?.avatar) return seller.value.avatar
  const name = seller.value?.username || 'user'
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(name)}&background=10b981&color=fff`
})

const formattedJoinDate = computed(() => {
  return seller.value?.joined_at || 'قريباً'
})

const newReview = reactive({
  rating: 5,
  comment: ''
})
const submittingReview = ref(false)

async function fetchSellerProfile(page = 1) {
  loading.value = true
  try {
    const res = await $fetch<any>(`${getApiBaseUrl()}/listings/seller/${id}/?page=${page}`)
    if (res.success && res.data) {
      seller.value = res.data.seller
      listings.value = res.data.listings || []
      reviews.value = res.data.reviews || []
      pagination.value = res.pagination || null
      currentPage.value = page
    }
  } catch (err) {
    console.error('Error fetching seller profile:', err)
  } finally {
    loading.value = false
  }
}

function changePage(page: number) {
  if (page < 1 || (pagination.value && page > pagination.value.total_pages)) return
  fetchSellerProfile(page)
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

async function submitReview() {
  if (!authStore.isLoggedIn) {
    alert('يرجى تسجيل الدخول أولاً لتتمكن من إضافة تقييم')
    return
  }

  if (!newReview.comment.trim()) {
    alert('يرجى كتابة تعليق')
    return
  }

  submittingReview.value = true
  try {
    const res = await $fetch<any>(`${getApiBaseUrl()}/listings/seller/${id}/review/`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${authStore.token}`
      },
      body: newReview
    })
    if (res.success) {
      alert('شكراً لك، تم نشر تقييمك بنجاح!')
      newReview.comment = ''
      newReview.rating = 5
      await fetchSellerProfile(currentPage.value)
    }
  } catch (err: any) {
    alert(err?.data?.message || 'تعذر إرسال التقييم')
  } finally {
    submittingReview.value = false
  }
}

watch(() => route.params.id, () => {
  fetchSellerProfile()
}, { immediate: true })

onMounted(() => {
  fetchSellerProfile()
})
</script>
