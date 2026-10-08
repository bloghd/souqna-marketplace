<template>
  <div class="max-w-xl mx-auto space-y-6">
    <div class="border-b border-gray-100 pb-4">
      <h1 class="text-xl font-bold text-gray-900">إعدادات الحساب والملف الشخصي</h1>
      <p class="text-xs text-gray-500 mt-1">تحديث بياناتك الشخصية، الصورة، وأمان الحساب</p>
    </div>

    <!-- رسائل التنبيه والنجاح -->
    <div v-if="successMsg" class="p-4 bg-green-50 text-green-700 border border-green-200 rounded-2xl text-sm flex items-center gap-2">
      <Icon name="lucide:check-circle" class="w-5 h-5 shrink-0" />
      <span>{{ successMsg }}</span>
    </div>

    <div v-if="errorMsg" class="p-4 bg-red-50 text-red-600 border border-red-200 rounded-2xl text-sm flex items-center gap-2">
      <Icon name="lucide:alert-circle" class="w-5 h-5 shrink-0" />
      <span>{{ errorMsg }}</span>
    </div>

    <form @submit.prevent="handleUpdateProfile" class="space-y-5 bg-white p-6 rounded-3xl border border-gray-100 shadow-sm">

      <!-- قسم الصورة الشخصية (Avatar) -->
      <div class="flex flex-col sm:flex-row items-center gap-5 p-4 bg-gray-50/80 rounded-2xl border border-gray-100">
        <div class="relative group">
          <img
            v-if="previewAvatar || authStore.user?.avatar"
            :src="previewAvatar || authStore.user?.avatar"
            class="w-20 h-20 rounded-full object-cover border-2 border-emerald-500 shadow-sm"
          />
          <div
            v-else
            class="w-20 h-20 rounded-full bg-emerald-100 text-emerald-700 flex items-center justify-center text-2xl font-bold border border-emerald-200"
          >
            {{ authStore.user?.name?.charAt(0) || 'م' }}
          </div>
        </div>

        <div class="text-center sm:text-start space-y-1.5 flex-1">
          <label class="block text-xs font-bold text-gray-800">الصورة الشخصية</label>
          <p class="text-[11px] text-gray-400">يمكنك تركها كما هي أو اختيار صورة شخصية جديدة</p>
          <label class="inline-flex items-center gap-1.5 px-3 py-1.5 bg-white border border-gray-200 hover:border-emerald-500 text-gray-700 hover:text-emerald-600 rounded-xl text-xs font-semibold cursor-pointer transition shadow-2xs">
            <Icon name="lucide:camera" class="w-4 h-4" />
            <span>اختر صورة</span>
            <input type="file" accept="image/*" class="hidden" @change="onAvatarSelected" />
          </label>
        </div>
      </div>

      <!-- الاسم -->
      <div>
        <label class="block text-xs font-semibold text-gray-700 mb-1.5">الاسم المعروض</label>
        <input
          v-model="form.name"
          type="text"
          required
          placeholder="اسمك الكامل"
          class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-emerald-500 focus:bg-white transition"
        />
      </div>

      <!-- البريد الإلكتروني -->
      <div>
        <label class="block text-xs font-semibold text-gray-700 mb-1.5">البريد الإلكتروني</label>
        <input
          v-model="form.email"
          type="email"
          required
          placeholder="example@mail.com"
          class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-emerald-500 focus:bg-white transition"
        />
      </div>

      <!-- رقم الهاتف -->
      <div>
        <label class="block text-xs font-semibold text-gray-700 mb-1.5">رقم الهاتف</label>
        <input
          v-model="form.phone"
          type="tel"
          dir="ltr"
          placeholder="01XXXXXXXXX"
          class="w-full bg-gray-50 border border-gray-200 rounded-xl py-3 px-4 focus:bg-white focus:border-emerald-600 focus:ring-2 focus:ring-emerald-500 outline-none transition text-sm text-right"
        />
      </div>

      <!-- كلمة المرور الجديدة (اختياري) -->
      <div class="pt-2 border-t border-gray-100">
        <label class="block text-xs font-semibold text-gray-700 mb-1.5">كلمة مرور جديدة (اتركها فارغة إذا لم ترد التغيير)</label>
        <input
          v-model="form.new_password"
          type="password"
          placeholder="••••••••"
          class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-emerald-500 focus:bg-white transition"
        />
      </div>

      <!-- كلمة المرور الحالية (شرط أمان أساسي) -->
      <div class="pt-4 border-t border-gray-100 bg-amber-50/50 p-4 rounded-2xl border border-amber-200/60">
        <label class="block text-xs font-bold text-amber-900 mb-1 flex items-center gap-1.5">
          <Icon name="lucide:shield-alert" class="w-4 h-4 text-amber-600" />
          تأكيد الهوية: كلمة المرور الحالية (مطلوبة لحفظ أي تعديل)
        </label>
        <p class="text-[11px] text-amber-700 mb-2">لحماية حسابك، يجب إدخال كلمة مرورك الحالية لتأكيد هذه التعديلات.</p>
        <input
          v-model="form.current_password"
          type="password"
          required
          placeholder="كلمة مرورك الحالية"
          class="w-full bg-white border border-amber-300 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-amber-500 transition"
        />
      </div>

      <div class="pt-2">
        <BaseButton type="submit" :loading="loading" class="w-full py-3.5">
          حفظ التعديلات
        </BaseButton>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
const authStore = useAuthStore()

const form = reactive({
  name: '',
  email: '',
  phone: '',
  new_password: '',
  current_password: ''
})

// دالة لتعبئة النموذج ببيانات المستخدم الحالية
function syncUserData() {
  if (authStore.user) {
    form.name = authStore.user.name || authStore.user.username || ''
    form.email = authStore.user.email || ''
    form.phone = authStore.user.phone || ''
  }
}

// مزامنة فورية ومراقبة في حال تأخر تحميل بيانات المستخدم
syncUserData()
watch(() => authStore.user, () => {
  syncUserData()
}, { deep: true, immediate: true })

const selectedAvatarFile = ref<File | null>(null)
const previewAvatar = ref<string | null>(null)

const loading = ref(false)
const successMsg = ref('')
const errorMsg = ref('')

function onAvatarSelected(e: any) {
  const file = e.target.files?.[0]
  if (file) {
    selectedAvatarFile.value = file
    previewAvatar.value = URL.createObjectURL(file)
  }
}

async function handleUpdateProfile() {
  successMsg.value = ''
  errorMsg.value = ''

  if (!form.current_password) {
    errorMsg.value = 'يرجى إدخال كلمة المرور الحالية لتأكيد التعديل'
    return
  }

  loading.value = true
  try {
    const formData = new FormData()
    formData.append('name', form.name)
    formData.append('email', form.email)
    formData.append('phone', form.phone)
    formData.append('current_password', form.current_password)
    if (form.new_password) {
      formData.append('new_password', form.new_password)
    }
    if (selectedAvatarFile.value) {
      formData.append('avatar', selectedAvatarFile.value)
    }

    const res = await $fetch<any>(`${getApiBaseUrl()}/auth/profile/update/`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${authStore.token}`
      },
      body: formData
    })

    if (res.success) {
      successMsg.value = res.message || 'تم تحديث البيانات بنجاح'
      if (res.data?.user) {
        authStore.user = { ...authStore.user, ...res.data.user }
        const userCookie = useCookie('user_data')
        userCookie.value = authStore.user
      }
      form.current_password = ''
      form.new_password = ''
      selectedAvatarFile.value = null
    }
  } catch (err: any) {
    errorMsg.value = err?.data?.message || err?.message || 'حدث خطأ أثناء حفظ البيانات'
  } finally {
    loading.value = false
  }
}

useHead({ title: 'إعدادات الحساب | سوقنا' })
</script>
