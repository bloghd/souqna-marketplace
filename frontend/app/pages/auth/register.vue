<template>
  <div class="max-w-md mx-auto mt-10 bg-white p-8 rounded-2xl shadow-sm border border-gray-100">
    <div class="text-center mb-6">
      <h1 class="text-2xl font-bold text-gray-900 mb-2">إنشاء حساب جديد</h1>
      <p class="text-gray-500 text-sm">سجل حسابك للبدء في البيع والشراء</p>
    </div>

    <form @submit.prevent="handleRegister" class="space-y-4">
      <div v-if="errorMessage" class="bg-red-50 text-red-600 p-3 rounded-lg text-xs border border-red-100">
        {{ errorMessage }}
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">الاسم بالكامل (ثنائي) *</label>
        <input v-model="form.name" type="text" required class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">البريد الإلكتروني *</label>
        <input v-model="form.email" type="email" dir="ltr" required placeholder="example@mail.com" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">رقم الهاتف *</label>
        <input v-model="form.phone" type="tel" dir="ltr" required placeholder="01X XXXX XXXX" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">المحافظة / المدينة *</label>
        <input v-model="form.location" type="text" required placeholder="مثال: الفيوم، القاهرة..." class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none text-sm" />
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">كلمة المرور (8 أحرف على الأقل) *</label>
        <input v-model="form.password" type="password" dir="ltr" required minlength="8" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
      </div>

      <BaseButton type="submit" block :loading="loading" class="mt-4">متابعة للتأكيد</BaseButton>

      <div class="text-center text-sm text-gray-500 mt-4 border-t border-gray-100 pt-4">
        لديك حساب بالفعل؟ <NuxtLink to="/auth/login" class="text-primary-600 font-bold hover:underline">تسجيل الدخول</NuxtLink>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: ['guest'] })
useHead({ title: 'إنشاء حساب جديد' })

const router = useRouter()
const route = useRoute()
const api = useApi()

const form = reactive({ name: '', email: '', phone: '', location: '', password: '' })
const errorMessage = ref('')
const loading = ref(false)

const handleRegister = async () => {
  errorMessage.value = ''

  if (form.name.trim().split(' ').length < 2) {
    errorMessage.value = 'يرجى إدخال اسمك الثنائي بشكل صحيح.'
    return
  }

  loading.value = true
  try {
    const cleanEmail = form.email.trim().toLowerCase()
    const res = await api<any>('/auth/register/', {
      method: 'POST',
      body: {
        ...form,
        email: cleanEmail
      }
    })

    if (res?.success) {
      if (process.client) {
        sessionStorage.setItem('pending_verify_email', cleanEmail)
      }
      const redirectParam = route.query.redirect ? { redirect: String(route.query.redirect) } : {}
      router.push({
        path: '/auth/verify',
        query: {
          email: cleanEmail,
          ...redirectParam
        }
      })
    } else {
      errorMessage.value = res?.message || 'فشل التسجيل، تأكد من صحة البيانات'
    }
  } catch (err: any) {
    // استخراج الرسالة العربية من السيرفر وتجاهل الأخطاء التقنية الخام
    const serverMsg = err?.data?.message || err?.response?._data?.message || err?._data?.message
    if (serverMsg) {
      errorMessage.value = serverMsg
    } else {
      errorMessage.value = 'تعذر إتمام عملية التسجيل، يرجى التحقق من البيانات والمحاولة لاحقاً'
    }
  } finally {
    loading.value = false
  }
}
</script>
