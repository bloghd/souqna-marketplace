<template>
  <div class="max-w-5xl mx-auto px-4 py-8">
    <div class="flex items-center justify-between mb-8">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">لوحة التحكم</h1>
        <p class="text-sm text-gray-500 mt-1">إدارة إعلاناتك وحسابك الشخصي</p>
      </div>
      <NuxtLink
        to="/listing/create"
        class="inline-flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-bold py-2.5 px-4 rounded-xl transition shadow-sm"
      >
        <Icon name="lucide:plus" class="w-4 h-4" />
        <span>أضف إعلان جديد</span>
      </NuxtLink>
    </div>

    <!-- بطاقات الإحصائيات -->
    <div class="grid grid-cols-2 sm:grid-cols-3 gap-4 mb-8">
      <div class="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4">
        <div class="w-12 h-12 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center shrink-0">
          <Icon name="lucide:tag" class="w-6 h-6" />
        </div>
        <div>
          <div class="text-2xl font-black text-gray-900">{{ pagination?.total_count ?? myListings?.length ?? 0 }}</div>
          <div class="text-xs font-medium text-gray-500">إعلاناتي المعروضة</div>
        </div>
      </div>

      <div class="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4">
        <div class="w-12 h-12 rounded-xl bg-red-50 text-red-600 flex items-center justify-center shrink-0">
          <Icon name="lucide:heart" class="w-6 h-6" />
        </div>
        <div>
          <div class="text-2xl font-black text-gray-900">{{ favStore.favoriteIds?.length || 0 }}</div>
          <div class="text-xs font-medium text-gray-500">المفضلة</div>
        </div>
      </div>
    </div>

    <!-- قائمة الإعلانات -->
    <div class="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
      <div class="p-5 border-b border-gray-100 flex items-center justify-between">
        <h2 class="font-bold text-gray-900 text-lg">
          إعلاناتي المعروضة
          <span v-if="pagination?.total_count" class="text-sm font-normal text-gray-500">({{ pagination.total_count }})</span>
        </h2>
      </div>

      <!-- حالة التحميل -->
      <div v-if="loading" class="p-8 text-center text-gray-400">
        جاري تحميل الإعلانات...
      </div>

      <!-- لا توجد إعلانات -->
      <div v-else-if="!myListings || myListings.length === 0" class="p-12 text-center">
        <Icon name="lucide:package-open" class="w-12 h-12 text-gray-300 mx-auto mb-3" />
        <p class="text-gray-500 text-sm mb-4">لم تقم بنشر أي إعلانات حتى الآن</p>
        <NuxtLink
          to="/listing/create"
          class="inline-flex items-center gap-2 text-emerald-600 font-bold text-sm hover:underline"
        >
          نشر أول إعلان الآن &larr;
        </NuxtLink>
      </div>

      <!-- جدول / كروت الإعلانات -->
      <div v-else class="divide-y divide-gray-100">
        <div
          v-for="item in myListings"
          :key="item.id"
          class="p-4 sm:p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 hover:bg-gray-50/50 transition"
        >
          <div class="flex items-center gap-4">
            <img
              :src="item.image"
              :alt="item.title"
              class="w-16 h-16 sm:w-20 sm:h-20 rounded-xl object-cover bg-gray-100 border border-gray-100 shrink-0"
              :class="{ 'opacity-60 grayscale': item.status === 'sold' }"
            />
            <div>
              <div class="flex items-center gap-2 mb-1">
                <span
                  v-if="item.status === 'sold'"
                  class="bg-slate-900 text-white text-[10px] font-bold px-2 py-0.5 rounded shadow-sm"
                >تم البيع</span>
                <span
                  v-else-if="item.status === 'reserved'"
                  class="bg-amber-600 text-white text-[10px] font-bold px-2 py-0.5 rounded shadow-sm"
                >محجوز</span>
                <span
                  v-else
                  class="bg-emerald-100 text-emerald-800 text-[10px] font-bold px-2 py-0.5 rounded shadow-sm"
                >متاح</span>

                <h3 class="font-bold text-gray-900 text-base line-clamp-1">{{ item.title }}</h3>
              </div>
              <div class="text-sm font-black text-emerald-600 mb-1">
                {{ item.price }} {{ item.currency || 'ج.م' }}
              </div>
              <div class="text-xs text-gray-400 flex items-center gap-3">
                <span>{{ item.location }}</span>
                <span>•</span>
                <span>{{ item.views }} مشاهدة</span>
              </div>
            </div>
          </div>

          <!-- أدوات الإعلان وتعديل الحالة -->
          <div class="flex flex-wrap items-center gap-2 w-full sm:w-auto justify-end border-t sm:border-t-0 pt-3 sm:pt-0">
            <!-- قائمة الحالة -->
            <select
              :value="item.status || 'available'"
              @change="onStatusChange(item, ($event.target as HTMLSelectElement).value)"
              :disabled="updatingStatusId === item.id"
              class="text-xs font-bold py-2 px-2.5 rounded-xl border border-gray-200 bg-gray-50 text-gray-700 hover:bg-white focus:outline-none focus:border-emerald-600 transition disabled:opacity-50 cursor-pointer"
            >
              <option value="available">🟢 متاح</option>
              <option value="reserved">🟡 محجوز</option>
              <option value="sold">⚪ تم البيع</option>
            </select>

            <NuxtLink
              :to="`/listing/${item.slug}`"
              class="px-3 py-2 text-xs font-semibold rounded-xl bg-gray-50 hover:bg-gray-100 text-gray-700 transition flex items-center gap-1"
            >
              <Icon name="lucide:external-link" class="w-4 h-4" />
              عرض
            </NuxtLink>

            <!-- زر تجديد الإعلان ليتصدر القائمة -->
            <button
              type="button"
              @click="handleBumpListing(item)"
              :disabled="bumpingId === item.id || item.status === 'sold'"
              class="px-3 py-2 text-xs font-semibold rounded-xl bg-emerald-50 hover:bg-emerald-100 text-emerald-700 transition flex items-center gap-1 disabled:opacity-50"
              title="تجديد تاريخ الإعلان ليتصدر نتائج البحث والأحدث"
            >
              <Icon v-if="bumpingId === item.id" name="lucide:loader-2" class="w-4 h-4 animate-spin text-emerald-600" />
              <Icon v-else name="lucide:arrow-up-circle" class="w-4 h-4 text-emerald-600" />
              تجديد
            </button>

            <NuxtLink
              :to="`/listing/edit/${item.id}`"
              class="px-3 py-2 text-xs font-semibold rounded-xl bg-blue-50 hover:bg-blue-100 text-blue-600 transition flex items-center gap-1"
            >
              <Icon name="lucide:edit-3" class="w-4 h-4" />
              تعديل
            </NuxtLink>

            <button
              type="button"
              @click="confirmDelete(item.id, item.title)"
              :disabled="deletingId === item.id"
              class="px-3 py-2 text-xs font-semibold rounded-xl bg-red-50 hover:bg-red-100 text-red-600 transition flex items-center gap-1 disabled:opacity-50"
            >
              <Icon name="lucide:trash-2" class="w-4 h-4" />
              حذف
            </button>
          </div>
        </div>
      </div>

      <!-- شريط الترقيم في الداشبورد -->
      <div v-if="pagination && pagination.total_pages > 1" class="p-4 border-t border-gray-100 flex items-center justify-center gap-2">
        <button
          type="button"
          :disabled="!pagination.has_previous"
          @click="changeDashboardPage(currentPage - 1)"
          class="px-3.5 py-1.5 text-xs font-bold rounded-xl border border-gray-200 bg-white hover:bg-gray-50 text-gray-700 disabled:opacity-40 disabled:cursor-not-allowed transition flex items-center gap-1"
        >
          <Icon name="lucide:chevron-right" class="w-3.5 h-3.5" />
          السابق
        </button>

        <span class="text-xs text-gray-500 font-semibold px-2">
          صفحة {{ currentPage }} من {{ pagination.total_pages }}
        </span>

        <button
          type="button"
          :disabled="!pagination.has_next"
          @click="changeDashboardPage(currentPage + 1)"
          class="px-3.5 py-1.5 text-xs font-bold rounded-xl border border-gray-200 bg-white hover:bg-gray-50 text-gray-700 disabled:opacity-40 disabled:cursor-not-allowed transition flex items-center gap-1"
        >
          التالي
          <Icon name="lucide:chevron-left" class="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const bumpingId = ref(null)

async function handleBumpListing(item) {
  if (!authStore.isLoggedIn || bumpingId.value === item.id) return
  bumpingId.value = item.id
  try {
    const res = await $fetch(`${getApiBaseUrl()}/listings/${item.id}/bump/`, {
      method: "POST",
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    if (res.success) {
      alert("🚀 تم تجديد الإعلان بنجاح وتصدره القائمة!")
      fetchMyListings(currentPage.value)
    } else {
      alert("فشل التجديد: " + (res.message || "خطأ"))
    }
  } catch (err) {
    alert(err?.data?.message || err?.message || "حدث خطأ أثناء التجديد")
  } finally {
    bumpingId.value = null
  }
}
const authStore = useAuthStore()
const favStore = useFavoritesStore()

const myListings = ref<any[]>([])
const pagination = ref<any>(null)
const currentPage = ref(1)
const loading = ref(true)
const deletingId = ref<number | null>(null)
const updatingStatusId = ref<number | null>(null)

async function fetchMyListings(page = 1) {
  if (!authStore.isLoggedIn) return
  loading.value = true
  try {
    const res = await $fetch<{ success: boolean; data: any[]; pagination?: any }>(
      `${getApiBaseUrl()}/listings/my-listings/?page=${page}`,
      {
        headers: {
          Authorization: `Bearer ${authStore.token}`
        }
      }
    )
    if (res.success && res.data) {
      myListings.value = res.data
      pagination.value = res.pagination || null
      currentPage.value = page
    }
  } catch (e) {
    console.error('Error fetching user listings:', e)
  } finally {
    loading.value = false
  }
}

function changeDashboardPage(page: number) {
  if (page < 1 || (pagination.value && page > pagination.value.total_pages)) return
  fetchMyListings(page)
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

async function onStatusChange(item: any, newStatus: string) {
  if (!authStore.isLoggedIn || updatingStatusId.value === item.id) return

  const oldStatus = item.status
  item.status = newStatus
  updatingStatusId.value = item.id

  try {
    const res = await $fetch<{ success: boolean; status: string; message: string }>(
      `${getApiBaseUrl()}/listings/${item.id}/status/`,
      {
        method: 'PATCH',
        headers: {
          Authorization: `Bearer ${authStore.token}`,
          'Content-Type': 'application/json'
        },
        body: { status: newStatus }
      }
    )

    if (res.success) {
      item.status = res.status || newStatus
    } else {
      item.status = oldStatus
      alert('فشل التحديث: ' + (res.message || 'خطأ غير معروف'))
    }
  } catch (err: any) {
    item.status = oldStatus
    alert(err?.data?.message || err?.message || 'حدث خطأ في الاتصال بالخادم')
  } finally {
    updatingStatusId.value = null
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
      if (pagination.value && pagination.value.total_count) {
        pagination.value.total_count -= 1
      }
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
  if (favStore.fetchFavorites) {
    favStore.fetchFavorites()
  }
})
</script>
