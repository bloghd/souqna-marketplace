<template>
  <div class="max-w-md mx-auto mt-10 bg-white p-8 rounded-2xl shadow-sm border border-gray-100 text-center">
    <div class="w-16 h-16 bg-blue-50 text-blue-500 rounded-full flex items-center justify-center mx-auto mb-4">
      <Icon name="lucide:shield-check" class="w-8 h-8" />
    </div>
    
    <h1 class="text-2xl font-bold text-gray-900 mb-2">تأكيد الحساب</h1>
    <p class="text-gray-500 mb-2 text-sm">
      أدخل رمز التأكيد المكون من 6 أرقام المرسل إلى: <br>
      <strong class="text-gray-900 dir-ltr inline-block mt-1 font-mono text-base">{{ targetEmail }}</strong>
    </p>

    <!-- عداد الوقت التنازلي 15 دقيقة -->
    <div class="my-4 p-3 bg-gray-50 rounded-xl border border-gray-100 flex items-center justify-center gap-2">
      <Icon name="lucide:timer" class="w-5 h-5" :class="timeLeft > 0 ? 'text-primary-600' : 'text-red-500'" />
      <span class="text-sm font-medium text-gray-600">ينتهي الرمز خلال:</span>
      <span class="font-mono font-bold text-base" :class="timeLeft > 0 ? 'text-primary-600' : 'text-red-500'">
        {{ formattedTime }}
      </span>
    </div>

    <!-- تنبيهات -->
    <div v-if="successMessage" class="mb-4 p-3 bg-green-50 text-green-700 text-sm rounded-lg border border-green-100">
      {{ successMessage }}
    </div>

    <div v-if="errorMessage" class="mb-4 p-3 bg-red-50 text-red-600 rounded-lg text-sm border border-red-100">
      {{ errorMessage }}
    </div>

    <form @submit.prevent="handleVerify" class="space-y-6">
      <div class="flex justify-center" dir="ltr">
        <input
          v-model="code"
          type="text"
          maxlength="6"
          pattern="[0-9]{6}"
          inputmode="numeric"
          placeholder="123456"
          required
          :disabled="timeLeft === 0"
          class="w-48 tracking-widest text-center text-3xl font-bold py-2 bg-gray-50 border border-gray-200 rounded-xl focus:border-primary-500 focus:bg-white outline-none disabled:bg-gray-100 disabled:text-gray-400"
        />
      </div>

      <BaseButton type="submit" block :disabled="code.trim().length !== 6 || timeLeft === 0" :loading="loading">
        {{ timeLeft === 0 ? 'انتهت صلاحية الرمز' : 'تأكيد الحساب والدخول' }}
      </BaseButton>

      <!-- زر إعادة إرسال الرمز -->
      <div class="pt-2">
        <button
          type="button"
          @click="handleResendCode"
          :disabled="timeLeft > 0 || resending"
          class="text-sm font-semibold transition"
          :class="timeLeft > 0 ? 'text-gray-400 cursor-not-allowed' : 'text-primary-600 hover:text-primary-700 hover:underline cursor-pointer'"
        >
          <span v-if="resending">جاري إعادة الإرسال...</span>
          <span v-else-if="timeLeft > 0">إعادة إرسال الرمز (متاح بعد انتهاء العداد)</span>
          <span v-else class="text-primary-600 underline">إعادة إرسال رمز جديد الآن</span>
        </button>
      </div>

      <NuxtLink to="/auth/register" class="block text-xs text-gray-500 hover:underline pt-2">
        العودة لتعديل البيانات
      </NuxtLink>
    </form>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: ['guest'] })
useHead({ title: 'تأكيد الحساب' })

const route = useRoute()
const router = useRouter()
const api = useApi()
const authStore = useAuthStore()

const code = ref('')
const errorMessage = ref('')
const successMessage = ref('')
const loading = ref(false)
const resending = ref(false)
const targetEmail = ref('')

// عداد 15 دقيقة = 15 * 60 = 900 ثانية
const TOTAL_SECONDS = 15 * 60
const timeLeft = ref(TOTAL_SECONDS)
let timerInterval: any = null

const formattedTime = computed(() => {
  const minutes = Math.floor(timeLeft.value / 60)
  const seconds = timeLeft.value % 60
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
})

const startCountdown = () => {
  if (timerInterval) clearInterval(timerInterval)
  timeLeft.value = TOTAL_SECONDS

  timerInterval = setInterval(() => {
    if (timeLeft.value > 0) {
      timeLeft.value--
    } else {
      clearInterval(timerInterval)
      errorMessage.value = 'انتهت صلاحية الرمز، يمكنك الآن طلب إعادة إرسال رمز جديد.'
    }
  }, 1000)
}

onMounted(() => {
  const queryEmail = (route.query.email as string) || ''
  if (queryEmail && queryEmail.includes('@')) {
    targetEmail.value = queryEmail
    if (process.client) sessionStorage.setItem('pending_verify_email', queryEmail)
  } else if (process.client) {
    targetEmail.value = sessionStorage.getItem('pending_verify_email') || ''
  }

  startCountdown()
})

onUnmounted(() => {
  if (timerInterval) clearInterval(timerInterval)
})

const handleVerify = async () => {
  errorMessage.value = ''
  successMessage.value = ''

  const finalEmail = targetEmail.value.trim()
  if (!finalEmail) {
    errorMessage.value = 'البريد الإلكتروني مفقود، يرجى إعادة محاولة التسجيل.'
    return
  }

  loading.value = true
  try {
    const res = await api<any>('/auth/verify-email/', {
      method: 'POST',
      body: {
        email: finalEmail,
        code: code.value.trim()
      }
    })

    if (res?.success) {
      successMessage.value = res.message || 'تم تأكيد الحساب بنجاح!'
      
      const user = res.user || res.data?.user
      const token = res.tokens?.access || res.tokens?.token || res.token || res.data?.token || res.data?.tokens?.access

      if (process.client) {
        sessionStorage.removeItem('pending_verify_email')
      }

      if (user && token && authStore?.setAuth) {
        authStore.setAuth(user, token)
      }

      const redirectUrl = (route.query.redirect as string) || '/profile'
      
      setTimeout(async () => {
        await navigateTo(redirectUrl)
      }, 700)
    } else {
      errorMessage.value = res?.message || 'رمز التحقق غير صحيح'
    }
  } catch (err: any) {
    errorMessage.value = err?.data?.message || err?.message || 'رمز التحقق غير صحيح أو انتهت صلاحيته'
  } finally {
    loading.value = false
  }
}
}

const handleResendCode = async () => {
  if (timeLeft.value > 0 || resending.value) return

  errorMessage.value = ''
  successMessage.value = ''
  resending.value = true

  try {
    const res = await api<any>('/auth/resend-code/', {
      method: 'POST',
      body: { email: targetEmail.value.trim() }
    })

    if (res?.success) {
      successMessage.value = 'تم إرسال رمز جديد! راجع نافذة السيرفر'
      code.value = ''
      startCountdown() // إعادة تشغيل عداد الـ 15 دقيقة
    } else {
      errorMessage.value = res?.message || 'تعذر إعادة الإرسال'
    }
  } catch (err: any) {
    errorMessage.value = err?.data?.message || 'تعذر الاتصال بالخادم'
  } finally {
    resending.value = false
  }
}
</script>
