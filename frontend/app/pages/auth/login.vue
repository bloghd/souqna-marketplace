<template>
  <div class="max-w-md mx-auto mt-10 bg-white p-8 rounded-2xl shadow-sm border border-gray-100">
    <div class="text-center mb-8">
      <h1 class="text-2xl font-bold text-gray-900 mb-2">تسجيل الدخول</h1>
      <p class="text-gray-500">مرحباً بعودتك إلى سوقنا</p>
    </div>

    <form @submit.prevent="handleLogin" class="space-y-5">
      <div v-if="errorMessage" class="bg-red-50 text-red-600 p-3 rounded-lg text-sm border border-red-100">
        {{ errorMessage }}
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">البريد الإلكتروني</label>
        <input v-model="form.email" type="email" required dir="ltr" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 focus:bg-white focus:ring-1 focus:ring-primary-500 outline-none transition-colors" />
      </div>

      <div>
        <div class="flex items-center justify-between mb-1">
          <label class="block text-sm font-medium text-gray-700">كلمة المرور</label>
          <NuxtLink to="/auth/forgot-password" class="text-xs text-primary-600 hover:underline font-medium">نسيت كلمة المرور؟</NuxtLink>
        </div>
        <input v-model="form.password" type="password" required dir="ltr" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 focus:bg-white focus:ring-1 focus:ring-primary-500 outline-none transition-colors" />
      </div>

      <div class="pt-2">
        <BaseButton type="submit" block :loading="authStore.loading">دخول</BaseButton>
      </div>
      
      <div class="text-center text-sm text-gray-500 mt-4 border-t border-gray-100 pt-4">
        ليس لديك حساب؟ 
        <NuxtLink to="/auth/register" class="text-primary-600 font-bold hover:underline">إنشاء حساب جديد</NuxtLink>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: ['guest'] })
useHead({ title: 'تسجيل الدخول' })

const authStore = useAuthStore()
const route = useRoute()
const router = useRouter()

const form = reactive({ email: 'admin@souqna.com', password: 'password' })
const errorMessage = ref('')

async function handleLogin() {
  errorMessage.value = ''
  try {
    await authStore.login(form)
    // التوجيه الذكي: العودة للرابط المحفوظ، أو للبروفايل كافتراضي
    const redirectUrl = route.query.redirect as string || '/dashboard'
    router.push(redirectUrl)
  } catch (err: any) {
    errorMessage.value = err
  }
}
</script>
