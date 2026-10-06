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
          <span>{{ listings.length }} إعلان معروض</span>
        </div>
      </div>
    </div>

    <!-- التبويبات -->
    <div class="flex border-b border-gray-200">
      <button
        @click="activeTab = 'listings'"
        class="flex-1 py-3 text-sm font-bold border-b-2 transition"
        :class="activeTab === 'listings' ? 'border-primary-600 text-primary-600' : 'border-transparent text-gray-500 hover:text-gray-800'"
      >
        إعلانات البائع ({{ listings.length }})
      </button>
      <button
        @click="activeTab = 'reviews'"
        class="flex-1 py-3 text-sm font-bold border-b-2 transition"
        :class="activeTab === 'reviews' ? 'border-primary-600 text-primary-600' : 'border-transparent text-gray-500 hover:text-gray-800'"
      >
        التقييمات والآراء ({{ reviews.length }})
      </button>
    </div>

    <!-- تبويب الإعلانات -->
    <div v-if="activeTab === 'listings'">
      <div v-if="loading" class="grid grid-cols-2 gap-4">
        <div v-for="i in 4" :key="i" class="h-48 bg-gray-100 rounded-2xl animate-pulse"></div>
      </div>

      <div
        v-else-if="!listings.length"
        class="bg-white p-8 rounded-3xl border border-gray-100 text-center py-14 shadow-sm"
      >
        <Icon name="lucide:package-open" class="w-12 h-12 text-gray-300 mx-auto mb-3" />
        <p class="text-sm text-gray-500">لا توجد إعلانات نشطة لهذا البائع حالياً</p>
      </div>

      <div v-else class="grid grid-cols-2 gap-3">
        <NuxtLink
          v-for="item in listings"
          :key="item.id"
          :to="`/listing/${item.slug}`"
          class="bg-white rounded-2xl border border-gray-100 overflow-hidden shadow-sm hover:shadow-md transition flex flex-col justify-between"
        >
          <div class="aspect-[4/3] bg-gray-100 relative">
            <img :src="item.image || 'https://placehold.co/400x300?text=No+Image'" class="w-full h-full object-cover" />
          </div>
          <div class="p-3">
            <h3 class="font-bold text-gray-800 text-sm truncate">{{ item.title }}</h3>
            <p class="text-primary-600 font-extrabold text-sm mt-1">
              {{ Number(item.price).toLocaleString('ar-EG') }} ج.م
            </p>
            <p class="text-[11px] text-gray-400 mt-1 flex items-center gap-1">
              <Icon name="lucide:map-pin" class="w-3 h-3" /> {{ item.location }}
            </p>
          </div>
        </NuxtLink>
      </div>
    </div>

    <!-- تبويب التقييمات -->
    <div v-if="activeTab === 'reviews'" class="space-y-4">
      <div v-if="authStore.isLoggedIn && authStore.user?.id !== seller?.id" class="bg-white p-5 rounded-3xl border border-gray-100 shadow-sm space-y-3">
        <h3 class="font-bold text-sm text-gray-800">أضف تقييمك للبائع</h3>
        <div class="flex items-center gap-2">
          <button
            v-for="star in 5"
            :key="star"
            type="button"
            @click="newReview.rating = star"
            class="text-2xl transition hover:scale-110"
          >
            <Icon
              name="lucide:star"
              :class="star <= newReview.rating ? 'fill-amber-400 text-amber-400' : 'text-gray-300'"
              class="w-6 h-6"
            />
          </button>
        </div>
        <textarea
          v-model="newReview.comment"
          rows="3"
          placeholder="اكتب تجربتك مع هذا البائع..."
          class="w-full bg-gray-50 border border-gray-200 rounded-xl p-3 text-xs outline-none focus:ring-2 focus:ring-primary-500"
        ></textarea>
        <BaseButton size="sm" :loading="submittingReview" @click="submitReview">نشر التقييم</BaseButton>
      </div>

      <div v-if="!reviews.length" class="bg-white p-8 rounded-3xl border border-gray-100 text-center py-10 shadow-sm">
        <Icon name="lucide:message-square-off" class="w-10 h-10 text-gray-300 mx-auto mb-2" />
        <p class="text-xs text-gray-500">لا توجد تقييمات لهذا البائع حتى الآن</p>
      </div>

      <div v-else class="space-y-3">
        <div
          v-for="rev in reviews"
          :key="rev.id"
          class="bg-white p-4 rounded-2xl border border-gray-100 shadow-sm space-y-1"
        >
          <div class="flex items-center justify-between">
            <span class="font-bold text-xs text-gray-800">{{ rev.reviewer_name }}</span>
            <div class="flex items-center text-amber-400">
              <Icon name="lucide:star" class="w-3.5 h-3.5 fill-current" v-for="s in rev.rating" :key="s" />
            </div>
          </div>
          <p class="text-xs text-gray-600">{{ rev.comment }}</p>
          <span class="text-[10px] text-gray-400 block">{{ rev.created_at }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const route = useRoute()
const authStore = useAuthStore()
const sellerId = computed(() => route.params.id)

const activeTab = ref('listings')
const loading = ref(true)
const submittingReview = ref(false)

const seller = ref<any>(null)
const listings = ref<any[]>([])
const reviews = ref<any[]>([])

const newReview = reactive({
  rating: 5,
  comment: ''
})

const sellerAvatar = computed(() => {
  if (seller.value?.avatar) return seller.value.avatar
  const name = seller.value?.name || 'مستخدم'
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(name)}&background=10b981&color=fff`
})

const formattedJoinDate = computed(() => {
  if (!seller.value) return 'غير محدد'
  if (seller.value.joined_year && seller.value.joined_month) {
    const monthsAr: Record<string, string> = {
      '01': 'يناير', '02': 'فبراير', '03': 'مارس', '04': 'أبريل',
      '05': 'مايو', '06': 'يونيو', '07': 'يوليو', '08': 'أغسطس',
      '09': 'سبتمبر', '10': 'أكتوبر', '11': 'نوفمبر', '12': 'ديسمبر'
    }
    const m = monthsAr[String(seller.value.joined_month).padStart(2, '0')] || seller.value.joined_month
    return `${m} ${seller.value.joined_year}`
  }
  return seller.value.joined_at || 'أكتوبر 2026'
})

async function fetchSellerProfile() {
  const id = sellerId.value
  if (!id) return
  loading.value = true
  try {
    // نطلب باستخدام window.location.hostname ليعمل سواء فتحت من localhost أو من IP التليفون
    const host = process.client ? window.location.hostname : '127.0.0.1'
    const res = await $fetch<any>(`http://${host}:8000/api/v1/seller/${id}/`)
    if (res?.success && res?.data) {
      seller.value = res.data.seller
      listings.value = res.data.listings || []
      reviews.value = res.data.reviews || []
    }
  } catch (e) {
    console.error('Error loading seller profile:', e)
  } finally {
    loading.value = false
  }
}

async function submitReview() {
  const id = sellerId.value
  if (!newReview.comment.trim()) {
    alert('يرجى كتابة تعليق على التقييم')
    return
  }
  submittingReview.value = true
  try {
    const host = process.client ? window.location.hostname : '127.0.0.1'
    const res = await $fetch<any>(`http://${host}:8000/api/v1/seller/${id}/review/`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${authStore.token}`
      },
      body: newReview
    })
    if (res.success) {
      alert('شكراً لك، تم نشر تقييمك بنجاح!')
      newReview.comment = ''
      await fetchSellerProfile()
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
