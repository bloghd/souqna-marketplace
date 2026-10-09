<template>
  <div class="space-y-6">
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-white">نظرة عامة على النظام</h1>
        <p class="text-gray-400 text-sm mt-1">مراقبة حية لأداء المنصة والإحصائيات الفعلية</p>
      </div>
      <div class="flex gap-2">
        <button 
          @click="exportToExcel" 
          :disabled="loading || activities.length === 0"
          class="bg-green-600 hover:bg-green-700 disabled:opacity-50 text-white px-4 py-2 rounded-lg text-sm font-medium flex items-center gap-2 transition-colors"
        >
          <Icon name="lucide:sheet" class="w-4 h-4" /> تصدير Excel
        </button>
        <button 
          @click="exportToPDF" 
          class="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg text-sm font-medium flex items-center gap-2 transition-colors"
        >
          <Icon name="lucide:file-text" class="w-4 h-4" /> تقرير PDF
        </button>
      </div>
    </div>

    <!-- مؤشر التحميل -->
    <div v-if="loading" class="text-center py-12 text-gray-400">
      جاري تحميل بيانات النظام...
    </div>

    <!-- رسالة الخطأ إن وجدت -->
    <div v-else-if="error" class="bg-red-900/50 border border-red-700 text-red-200 p-4 rounded-xl">
      {{ error }}
    </div>

    <div v-else class="space-y-6">
      <!-- الإحصائيات السريعة -->
      <div class="grid grid-cols-1 md:grid-cols-4 gap-4" id="report-content">
        <div class="bg-gray-800 border border-gray-700 p-5 rounded-xl">
          <div class="text-gray-400 text-sm mb-1 flex items-center justify-between">إجمالي المستخدمين <Icon name="lucide:users" class="text-blue-400" /></div>
          <div class="text-3xl font-bold text-white">{{ stats.total_users }}</div>
          <div class="text-xs text-green-400 mt-2 flex items-center gap-1"><Icon name="lucide:check-circle" class="w-3 h-3" /> حسابات مسجلة</div>
        </div>

        <div class="bg-gray-800 border border-gray-700 p-5 rounded-xl">
          <div class="text-gray-400 text-sm mb-1 flex items-center justify-between">الإعلانات النشطة <Icon name="lucide:layout-list" class="text-primary-400" /></div>
          <div class="text-3xl font-bold text-white">{{ stats.total_listings }}</div>
          <div class="text-xs text-green-400 mt-2 flex items-center gap-1"><Icon name="lucide:check-circle" class="w-3 h-3" /> معروضة في السوق</div>
        </div>

        <div class="bg-gray-800 border border-gray-700 p-5 rounded-xl">
          <div class="text-gray-400 text-sm mb-1 flex items-center justify-between">الرسائل المتبادلة <Icon name="lucide:message-square" class="text-purple-400" /></div>
          <div class="text-3xl font-bold text-white">{{ stats.total_messages }}</div>
          <div class="text-xs text-purple-400 mt-2 flex items-center gap-1"><Icon name="lucide:activity" class="w-3 h-3" /> محادثات بين البائع والمشتري</div>
        </div>

        <div class="bg-gray-800 border border-gray-700 p-5 rounded-xl">
          <div class="text-gray-400 text-sm mb-1 flex items-center justify-between">البلاغات المعلقة <Icon name="lucide:alert-triangle" class="text-amber-400" /></div>
          <div class="text-3xl font-bold text-amber-400">{{ stats.pending_reports }}</div>
          <div class="text-xs text-gray-400 mt-2">لا توجد بلاغات حرجة حالياً</div>
        </div>
      </div>

      <!-- جدول أحدث العمليات الفعلية -->
      <div class="bg-gray-800 border border-gray-700 rounded-xl overflow-hidden">
        <div class="p-4 border-b border-gray-700 font-bold text-white flex justify-between items-center">
          <span>سجل العمليات الأحدث (Live)</span>
          <span class="text-xs text-gray-400">آخر 5 إعلانات مسجلة</span>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full text-sm text-right">
            <thead class="bg-gray-900/50 text-gray-400">
              <tr>
                <th class="px-4 py-3">العملية</th>
                <th class="px-4 py-3">المستخدم</th>
                <th class="px-4 py-3">التفاصيل</th>
                <th class="px-4 py-3">التوقيت</th>
                <th class="px-4 py-3">الحالة</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-700 text-gray-200">
              <tr v-for="(act, idx) in activities" :key="idx" class="hover:bg-gray-700/50">
                <td class="px-4 py-3">{{ act.type }}</td>
                <td class="px-4 py-3 font-medium">{{ act.user }}</td>
                <td class="px-4 py-3 text-gray-400">{{ act.details }}</td>
                <td class="px-4 py-3" dir="ltr">{{ act.time }}</td>
                <td class="px-4 py-3">
                  <span class="bg-green-500/20 text-green-400 px-2 py-1 rounded text-xs">{{ act.status }}</span>
                </td>
              </tr>
              <tr v-if="activities.length === 0">
                <td colspan="5" class="text-center py-6 text-gray-500">لا توجد عمليات مسجلة حديثاً</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ 
  layout: 'admin',
  middleware: ['admin'] 
})
useHead({ title: 'لوحة التحكم - الإدارة' })

const { getApiBaseUrl } = useApi()
const authStore = useAuthStore()

const loading = ref(true)
const error = ref('')
const stats = ref({
  total_users: 0,
  total_listings: 0,
  total_messages: 0,
  pending_reports: 0
})
const activities = ref<Array<{ type: string; user: string; details: string; time: string; status: string }>>([])

const fetchStats = async () => {
  loading.value = true
  error.value = ''
  try {
    const apiBase = getApiBaseUrl()
    const token = authStore.token
    const res = await $fetch<{ success: boolean; data: any }>(`${apiBase}/admin/stats/`, {
      headers: {
        Authorization: `Bearer ${token}`
      }
    })

    if (res.success && res.data) {
      stats.value.total_users = res.data.total_users || 0
      stats.value.total_listings = res.data.total_listings || 0
      stats.value.total_messages = res.data.total_messages || 0
      stats.value.pending_reports = res.data.pending_reports || 0
      activities.value = res.data.activities || []
    }
  } catch (err: any) {
    error.value = 'تعذر تحميل إحصائيات النظام. تأكد من امتلاك حسابك لصلاحيات المشرف.'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchStats()
})

// تصدير حقيقي إلى CSV (Excel)
const exportToExcel = () => {
  if (activities.value.length === 0) return

  let csvContent = "data:text/csv;charset=utf-8,\uFEFFالعملية,المستخدم,التفاصيل,التوقيت,الحالة\n"
  activities.value.forEach(act => {
    csvContent += `"${act.type}","${act.user}","${act.details}","${act.time}","${act.status}"\n`
  })

  const encodedUri = encodeURI(csvContent)
  const link = document.createElement("a")
  link.setAttribute("href", encodedUri)
  link.setAttribute("download", `souqna_admin_report_${new Date().toISOString().slice(0, 10)}.csv`)
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

const exportToPDF = () => {
  window.print()
}
</script>

<style>
@media print {
  body { background: white; color: black; }
  aside, button { display: none !important; }
  .bg-gray-800 { background: white !important; color: black !important; border: 1px solid #ccc; }
  .text-white, .text-gray-400, .text-primary-400 { color: black !important; }
}
</style>
