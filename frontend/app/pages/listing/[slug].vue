<template>
  <div v-if="pending" class="animate-pulse space-y-4">
    <div class="aspect-[4/3] bg-gray-200 rounded-2xl"></div>
    <div class="h-8 bg-gray-200 rounded w-1/2 mt-4"></div>
    <div class="h-6 bg-gray-200 rounded w-1/4"></div>
  </div>

  <div v-else-if="error" class="text-center py-20">
    <h2 class="text-2xl font-bold text-red-500 mb-2">حدث خطأ</h2>
    <p class="text-gray-500 mb-6">لم نتمكن من العثور على الإعلان، ربما تم حذفه.</p>
    <BaseButton to="/">العودة للرئيسية</BaseButton>
  </div>

  <div v-else-if="listing" class="pb-24 md:pb-0">
    <!-- Breadcrumbs -->
    <div class="flex items-center gap-2 text-sm text-gray-500 mb-4 overflow-x-auto whitespace-nowrap pb-1">
      <NuxtLink to="/" class="hover:text-primary-600 transition-colors">الرئيسية</NuxtLink>
      <Icon name="lucide:chevron-left" class="w-4 h-4 text-gray-400" />
      <NuxtLink :to="'/category/' + (listing.category?.slug || '')" class="hover:text-primary-600 transition-colors">
        {{ listing.category?.name || 'جميع الفئات' }}
      </NuxtLink>
      <Icon name="lucide:chevron-left" class="w-4 h-4 text-gray-400" />
      <span class="text-gray-900 font-medium truncate max-w-[200px]">{{ listing.title }}</span>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-6 md:gap-8">
      <!-- القسم الأيمن (التفاصيل) -->
      <div class="md:col-span-2 space-y-6">
        <DomainListingGallery :images="listing.images" />

        <!-- كارت السعر والعنوان -->
        <div class="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm space-y-4">
          <div class="flex items-start justify-between gap-4">
            <div>
              <h1 class="text-2xl font-bold text-gray-900 leading-tight mb-3">{{ listing.title }}</h1>
              <div class="flex flex-wrap items-center gap-4 text-sm text-gray-500">
                <span class="flex items-center gap-1.5"><Icon name="lucide:clock" class="w-4 h-4" /> {{ listing.createdAt }}</span>
                <span class="flex items-center gap-1.5"><Icon name="lucide:map-pin" class="w-4 h-4" /> {{ listing.location }}</span>
                <span class="flex items-center gap-1.5"><Icon name="lucide:eye" class="w-4 h-4" /> {{ listing.views }} مشاهدة</span>
              </div>
            </div>

            <div class="flex items-center gap-1.5 shrink-0">
              <a
                :href="'https://api.whatsapp.com/send?text=' + encodeURIComponent((listing.title || '') + ' ' + shareUrl)"
                target="_blank"
                title="نشر على واتساب"
                class="w-9 h-9 flex items-center justify-center rounded-full bg-emerald-50 hover:bg-emerald-100 text-emerald-600 transition-all"
              >
                <Icon name="lucide:message-circle" class="w-4 h-4" />
              </a>

              <button
                @click="copyListingLink"
                :title="copied ? 'تم النسخ!' : 'نسخ رابط الإعلان'"
                class="w-9 h-9 flex items-center justify-center rounded-full transition-all"
                :class="copied ? 'bg-emerald-600 text-white' : 'bg-gray-100 hover:bg-gray-200 text-gray-600'"
              >
                <Icon :name="copied ? 'lucide:check' : 'lucide:copy'" class="w-4 h-4" />
              </button>
            </div>
          </div>

          <div class="text-3xl font-bold text-primary-700" dir="ltr" style="text-align: right;">
            {{ Number(listing.price).toLocaleString('ar-EG') }} <span class="text-lg font-normal">ج.م</span>
          </div>
        </div>

        <!-- المواصفات -->
        <div class="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm">
          <h2 class="text-lg font-bold text-gray-900 mb-4">المواصفات</h2>
          <div class="grid grid-cols-2 md:grid-cols-3 gap-4">
            <div class="bg-gray-50 p-3 rounded-xl border border-gray-100">
              <span class="block text-xs text-gray-500 mb-1">الحالة</span>
              <span class="font-medium text-gray-900">{{ listing.condition || 'مستعمل' }}</span>
            </div>
            <div class="bg-gray-50 p-3 rounded-xl border border-gray-100">
              <span class="block text-xs text-gray-500 mb-1">المدينة</span>
              <span class="font-medium text-gray-900">{{ listing.location || 'غير محدد' }}</span>
            </div>
          </div>
        </div>

        <!-- الوصف -->
        <div class="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm">
          <h2 class="text-lg font-bold text-gray-900 mb-4">الوصف</h2>
          <p class="text-gray-700 leading-relaxed whitespace-pre-line text-[15px]">{{ listing.description }}</p>
        </div>
      </div>

      <!-- القسم الأيسر (البائع والأمان) -->
      <div class="space-y-4">
        <!-- أزرار التواصل للكمبيوتر -->
        <div class="hidden md:flex flex-col gap-3">
          <a
            :href="sellerPhone ? `tel:${sellerPhone}` : undefined"
            @click="!sellerPhone && alertNoPhone()"
            class="flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-3.5 px-4 rounded-xl transition text-center cursor-pointer"
          >
            <Icon name="lucide:phone" class="w-5 h-5" />
            <span>{{ sellerPhone || 'اتصال بالبائع' }}</span>
          </a>

          <BaseButton size="lg" variant="secondary" block @click="startChat" :loading="chatLoading">
            <Icon name="lucide:message-square" class="w-5 h-5 me-2" /> إرسال رسالة
          </BaseButton>
        </div>

        <DomainSellerCard v-if="listing?.seller" :seller="listing.seller" />

        <!-- نصائح الأمان -->
        <div class="bg-blue-50/50 p-5 rounded-2xl border border-blue-100">
          <h3 class="font-bold text-blue-900 flex items-center gap-2 mb-3">
            <Icon name="lucide:shield-alert" class="w-5 h-5 text-blue-600" />
            نصائح لتعامل آمن
          </h3>
          <ul class="text-sm text-blue-800 space-y-2.5 list-disc list-inside">
            <li>قابل البائع في مكان عام مثل مول أو محطة.</li>
            <li>افحص المنتج وتأكد منه قبل الدفع.</li>
            <li>لا تقم بتحويل أي مبالغ مالية مسبقاً.</li>
          </ul>

          <!-- زر الإبلاغ عن الإعلان المخالف -->
          <button
            @click="showReportModal = true"
            class="w-full mt-4 py-2 px-3 text-xs font-semibold text-red-600 hover:text-red-700 bg-red-50 hover:bg-red-100 rounded-xl transition flex items-center justify-center gap-1.5 cursor-pointer border border-red-100"
          >
            <Icon name="lucide:flag" class="w-4 h-4" />
            <span>إبلاغ عن هذا الإعلان</span>
          </button>
        </div>
      </div>
    </div>

    <!-- أزرار التواصل للموبايل (أسفل الشاشة) -->
    <div class="md:hidden fixed bottom-0 start-0 w-full bg-white border-t border-gray-200 p-3 z-40 flex items-center gap-2 shadow-[0_-10px_20px_rgba(0,0,0,0.08)] pb-safe">
      <template v-if="sellerPhone">
        <a
          :href="'https://wa.me/2' + String(sellerPhone).replace(/\D/g, '') + '?text=' + encodeURIComponent('مرحباً، بخصوص إعلانك على سوقنا: ' + (listing?.title || ''))"
          target="_blank"
          class="flex-1 flex items-center justify-center gap-1.5 bg-[#25D366] hover:bg-[#20ba5a] text-white font-bold py-3 px-1 rounded-xl text-xs transition shadow-xs"
        >
          <Icon name="lucide:message-circle" class="w-4 h-4" />
          <span>واتساب</span>
        </a>

        <a
          :href="'tel:' + sellerPhone"
          class="flex-1 flex items-center justify-center gap-1.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-3 px-1 rounded-xl text-xs transition shadow-xs"
        >
          <Icon name="lucide:phone" class="w-4 h-4" />
          <span>اتصال</span>
        </a>
      </template>

      <BaseButton
        class="flex-1 py-3 text-xs"
        :variant="sellerPhone ? 'secondary' : 'primary'"
        @click="startChat"
        :loading="chatLoading"
      >
        <Icon name="lucide:message-square" class="w-4 h-4 me-1" /> رسالة
      </BaseButton>
    </div>

    <!-- نافذة منبثقة لتقديم البلاغ -->
    <div v-if="showReportModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-xs p-4">
      <div class="bg-white rounded-2xl p-5 w-full max-w-md shadow-2xl border border-gray-100 space-y-4">
        <div class="flex items-center justify-between border-b pb-3">
          <div class="flex items-center gap-2 text-red-600 font-bold text-base">
            <Icon name="lucide:shield-alert" class="w-5 h-5" />
            <h3>إبلاغ عن إعلان مخالف</h3>
          </div>
          <button @click="showReportModal = false" class="text-gray-400 hover:text-gray-600 text-lg cursor-pointer">✕</button>
        </div>

        <div class="space-y-3 text-right">
          <div>
            <label class="block text-xs font-bold text-gray-700 mb-1">سبب الإبلاغ *</label>
            <select v-model="reportForm.reason" class="w-full bg-gray-50 border border-gray-200 rounded-xl px-3 py-2 text-xs text-gray-800 focus:outline-none focus:border-red-500 cursor-pointer">
              <option value="fraud">احتيال أو نصب</option>
              <option value="prohibited">سلعة أو خدمة محظورة</option>
              <option value="misleading">معلومات مضللة أو سعر وهمي</option>
              <option value="offensive">محتوى غير لائق أو مسيء</option>
              <option value="duplicate">إعلان مكرر أو سبام</option>
              <option value="other">سبب آخر</option>
            </select>
          </div>

          <div>
            <label class="block text-xs font-bold text-gray-700 mb-1">تفاصيل إضافية توضح المخالفة</label>
            <textarea v-model="reportForm.details" rows="3" placeholder="اكتب توضيحاً للإدارة لمساعدتنا في فحص الإعلان..." class="w-full bg-gray-50 border border-gray-200 rounded-xl p-3 text-xs text-gray-800 focus:outline-none focus:border-red-500"></textarea>
          </div>
        </div>

        <div class="flex items-center gap-2 pt-2">
          <button
            @click="submitReport"
            :disabled="reportLoading"
            class="flex-1 bg-red-600 hover:bg-red-700 text-white font-bold py-2.5 rounded-xl text-xs flex items-center justify-center gap-1.5 transition cursor-pointer"
          >
            <Icon v-if="reportLoading" name="lucide:loader" class="animate-spin w-4 h-4" />
            <span>إرسال البلاغ</span>
          </button>
          <button @click="showReportModal = false" class="px-4 py-2.5 rounded-xl text-xs font-semibold text-gray-600 hover:bg-gray-100 transition cursor-pointer">
            إلغاء
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const route = useRoute()
const requestUrl = useRequestURL()
const shareUrl = computed(() => requestUrl.href)
const router = useRouter()
const authStore = useAuthStore()
const chatStore = useChatStore()
const api = useApi()

const slug = decodeURIComponent(route.params.slug as string)
const chatLoading = ref(false)

const { data: listingData, pending, error } = await useAsyncData(`listing-${slug}`, () =>
  api(`/listings/${slug}/`)
)
const listing = computed(() => {
  const d: any = listingData.value
  return d?.data || d || null
})

const sellerPhone = computed(() => {
  const p = listing.value?.phone || listing.value?.seller?.phone || listing.value?.seller_phone || listing.value?.contact_phone
  return (p && String(p).trim().length > 0) ? String(p).trim() : null
})

function alertNoPhone() {
  alert('رقم هاتف البائع غير متاح حالياً، يمكنك مراسلته عبر الشات.')
}

async function startChat() {
  if (!authStore.isAuthenticated) {
    return router.push(`/auth/login?redirect=${encodeURIComponent(route.fullPath)}`)
  }

  if (authStore.user?.id === listing.value?.seller?.id) {
    alert('هذا إعلانك الخاص!')
    return
  }

  chatLoading.value = true
  try {
    const res: any = await api(`/chat/start/${listing.value.id}/`, {
      method: 'POST',
      body: {
        message: `مرحباً، بخصوص إعلانك "${listing.value.title}" هل لا يزال متاحاً؟`,
        content: `مرحباً، بخصوص إعلانك "${listing.value.title}" هل لا يزال متاحاً؟`
      }
    })
    if (res.success && res.data) {
      if (chatStore.startPolling) chatStore.startPolling(res.data.id)
      router.push(`/messages/${res.data.id}`)
    }
  } catch (err: any) {
    console.error('Chat start error:', err)
    const errorMsg = err?.data?.message || err?.message || 'تعذر بدء المحادثة، تأكد من الاتصال'
    alert(errorMsg)
  } finally {
    chatLoading.value = false
  }
}

const copied = ref(false)
function copyListingLink() {
  if (typeof window !== 'undefined') {
    navigator.clipboard.writeText(window.location.href).then(() => {
      copied.value = true
      setTimeout(() => { copied.value = false }, 2000)
    }).catch(() => {
      const input = document.createElement('input')
      input.value = window.location.href
      document.body.appendChild(input)
      input.select()
      document.execCommand('copy')
      document.body.removeChild(input)
      copied.value = true
      setTimeout(() => { copied.value = false }, 2000)
    })
  }
}

// نظام البلاغات
const showReportModal = ref(false)
const reportLoading = ref(false)
const reportForm = ref({
  reason: 'fraud',
  details: ''
})

async function submitReport() {
  if (!authStore.isAuthenticated) {
    alert('يرجى تسجيل الدخول أولاً لتقديم بلاغ')
    return navigateTo('/auth/login')
  }

  reportLoading.value = true
  try {
    const targetId = listing.value?.id
    const res: any = await api(`/listings/${targetId}/report/`, {
      method: 'POST',
      body: reportForm.value
    })
    if (res.success) {
      alert(res.message || 'تم استلام بلاغك بنجاح وسيقوم فريق الإدارة بمراجعته.')
      showReportModal.value = false
      reportForm.value = { reason: 'fraud', details: '' }
    }
  } catch (err: any) {
    alert(err?.data?.message || 'حدث خطأ أثناء إرسال البلاغ')
  } finally {
    reportLoading.value = false
  }
}

useHead({
  title: computed(() => listing.value?.title ? `${listing.value.title} | سوقنا` : 'تحميل الإعلان...')
})
</script>
