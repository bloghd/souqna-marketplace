<template>
  <div class="max-w-md mx-auto mt-10 bg-white p-8 rounded-2xl shadow-sm border border-gray-100">
    <!-- تنبيه الخطأ العام -->
    <div v-if="errorMessage" class="mb-4 p-3 bg-red-50 text-red-700 text-sm rounded-lg border border-red-100 flex items-center justify-between">
      <span>{{ errorMessage }}</span>
      <button @click="errorMessage = ''" class="text-red-500 hover:text-red-700">✕</button>
    </div>

    <!-- تنبيه النجاح العام -->
    <div v-if="successMessage" class="mb-4 p-3 bg-green-50 text-green-700 text-sm rounded-lg border border-green-100">
      {{ successMessage }}
    </div>

    <!-- الخطوة 1: طلب الكود -->
    <div v-if="step === 'request'">
      <h1 class="text-2xl font-bold text-gray-900 mb-2">نسيت كلمة المرور؟</h1>
      <p class="text-gray-500 mb-6 text-sm">أدخل بريدك الإلكتروني وسنرسل لك رمز تأكيد لإعادة التعيين.</p>
      
      <form @submit.prevent="handleRequestCode" class="space-y-4">
        <div>
          <label class="block text-sm text-gray-700 mb-1">البريد الإلكتروني</label>
          <input 
            type="email" 
            v-model="email" 
            dir="ltr" 
            required 
            placeholder="example@mail.com" 
            class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 focus:bg-white outline-none transition" 
          />
        </div>
        <BaseButton type="submit" block :disabled="loading">
          {{ loading ? 'جاري الإرسال...' : 'إرسال الرمز' }}
        </BaseButton>
      </form>
    </div>

    <!-- الخطوة 2: إدخال الكود (OTP) -->
    <div v-else-if="step === 'verify'" class="text-center">
      <h1 class="text-2xl font-bold text-gray-900 mb-2">أدخل رمز التأكيد</h1>
      <p class="text-gray-500 mb-6 text-sm">أدخل الرمز المكون من 6 أرقام المرسل إلى {{ email }}</p>
      
      <form @submit.prevent="handleVerifyStep" class="space-y-6">
        <div class="flex justify-center" dir="ltr">
          <input 
            type="text" 
            v-model="code" 
            maxlength="6" 
            pattern="[0-9]{6}"
            inputmode="numeric"
            placeholder="123456" 
            required 
            class="w-48 tracking-widest text-center text-3xl font-bold py-2 bg-gray-50 border border-gray-200 rounded-xl focus:border-primary-500 focus:bg-white outline-none" 
          />
        </div>
        <BaseButton type="submit" block :disabled="code.length !== 6">متابعة تعيين كلمة المرور</BaseButton>
        <button type="button" @click="step = 'request'" class="text-xs text-primary-600 hover:underline">
          تعديل البريد الإلكتروني أو إعادة الإرسال
        </button>
      </form>
    </div>

    <!-- الخطوة 3: تعيين كلمة مرور جديدة -->
    <div v-else-if="step === 'reset'">
      <h1 class="text-2xl font-bold text-gray-900 mb-2">تعيين كلمة مرور جديدة</h1>
      <p class="text-gray-500 mb-6 text-sm">أدخل كلمة المرور الجديدة لتأكيد حسابك.</p>
      
      <form @submit.prevent="handleConfirmReset" class="space-y-4">
        <div>
          <label class="block text-sm text-gray-700 mb-1">كلمة المرور الجديدة</label>
          <input 
            type="password" 
            v-model="pass1" 
            required 
            minlength="8" 
            class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 focus:bg-white outline-none" 
          />
        </div>
        <div>
          <label class="block text-sm text-gray-700 mb-1">تأكيد كلمة المرور</label>
          <input 
            type="password" 
            v-model="pass2" 
            required 
            minlength="8" 
            class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 focus:bg-white outline-none" 
          />
        </div>
        <div v-if="passError" class="text-xs text-red-500">{{ passError }}</div>
        <BaseButton type="submit" block :disabled="loading">
          {{ loading ? 'جاري الحفظ...' : 'تغيير كلمة المرور' }}
        </BaseButton>
      </form>
    </div>

    <NuxtLink v-if="step === 'request'" to="/auth/login" class="block text-center text-sm text-gray-500 mt-6 hover:text-primary-600 transition">
      العودة لتسجيل الدخول
    </NuxtLink>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: ['guest'] })
useHead({ title: 'استعادة كلمة المرور' })

const { getApiBaseUrl } = useApi()
const router = useRouter()

const step = ref<'request' | 'verify' | 'reset'>('request')
const email = ref('')
const code = ref('')
const pass1 = ref('')
const pass2 = ref('')
const passError = ref('')
const errorMessage = ref('')
const successMessage = ref('')
const loading = ref(false)

const handleRequestCode = async () => {
  errorMessage.value = ''
  successMessage.value = ''
  loading.value = true

  try {
    const apiBase = getApiBaseUrl()
    const res = await $fetch<{ success: boolean; message: string }>(`${apiBase}/auth/password-reset-request/`, {
      method: 'POST',
      body: { email: email.value.trim() }
    })

    if (res.success) {
      successMessage.value = res.message
      step.value = 'verify'
    } else {
      errorMessage.value = res.message || 'حدث خطأ أثناء إرسال الرمز'
    }
  } catch (err: any) {
    errorMessage.value = err?.data?.message || 'تعذر الاتصال بالخادم، يرجى المحاولة لاحقاً'
  } finally {
    loading.value = false
  }
}

const handleVerifyStep = () => {
  errorMessage.value = ''
  if (code.value.trim().length === 6) {
    step.value = 'reset'
  } else {
    errorMessage.value = 'يرجى إدخال رمز مكون من 6 أرقام'
  }
}

const handleConfirmReset = async () => {
  passError.value = ''
  errorMessage.value = ''

  if (pass1.value !== pass2.value) {
    passError.value = 'كلمتا المرور غير متطابقتين'
    return
  }
  if (pass1.value.length < 8) {
    passError.value = 'كلمة المرور يجب أن لا تقل عن 8 أحرف'
    return
  }

  loading.value = true
  try {
    const apiBase = getApiBaseUrl()
    const res = await $fetch<{ success: boolean; message: string }>(`${apiBase}/auth/password-reset-confirm/`, {
      method: 'POST',
      body: {
        email: email.value.trim(),
        code: code.value.trim(),
        new_password: pass1.value
      }
    })

    if (res.success) {
      alert(res.message || 'تم تحديث كلمة المرور بنجاح')
      router.push('/auth/login')
    } else {
      errorMessage.value = res.message || 'فشل تغيير كلمة المرور'
    }
  } catch (err: any) {
    errorMessage.value = err?.data?.message || 'الرمز غير صحيح أو انتهت صلاحيته'
  } finally {
    loading.value = false
  }
}
</script>
