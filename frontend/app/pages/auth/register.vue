<template>
  <div class="max-w-md mx-auto mt-10 bg-white p-8 rounded-2xl shadow-sm border border-gray-100">
    <div class="text-center mb-6">
      <h1 class="text-2xl font-bold text-gray-900 mb-2">إنشاء حساب جديد</h1>
    </div>

    <form @submit.prevent="handleRegister" class="space-y-4">
      <div v-if="errors.length" class="bg-red-50 text-red-600 p-3 rounded-lg text-xs border border-red-100">
        <ul class="list-disc list-inside">
          <li v-for="err in errors" :key="err">{{ err }}</li>
        </ul>
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">الاسم بالكامل (ثنائي) *</label>
        <input v-model="form.name" type="text" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
      </div>
      
      <!-- حقل البريد الإلكتروني (الجديد) -->
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">البريد الإلكتروني *</label>
        <input v-model="form.email" type="email" dir="ltr" placeholder="example@mail.com" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
      </div>
      
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">رقم الهاتف المصري *</label>
        <input v-model="form.phone" type="tel" dir="ltr" placeholder="01X XXXX XXXX" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">المحافظة / العنوان *</label>
        <select v-model="form.location" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none text-sm">
          <option value="" disabled>اختر المحافظة...</option>
          <option value="القاهرة">القاهرة</option>
          <option value="الفيوم">الفيوم</option>
          <option value="الإسكندرية">الإسكندرية</option>
        </select>
      </div>

      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">كلمة المرور (8 أحرف) *</label>
        <input v-model="form.password" type="password" dir="ltr" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
      </div>

      <BaseButton type="submit" block class="mt-4">متابعة للتأكيد</BaseButton>
      
      <div class="text-center text-sm text-gray-500 mt-4 border-t border-gray-100 pt-4">
        لديك حساب؟ <NuxtLink to="/auth/login" class="text-primary-600 font-bold hover:underline">تسجيل الدخول</NuxtLink>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: ['guest'] })
useHead({ title: 'إنشاء حساب' })
const router = useRouter()

const form = reactive({ name: '', email: '', phone: '', location: '', password: '' })
const errors = ref<string[]>([])

const handleRegister = () => {
  errors.value = []
  
  if (form.name.trim().split(' ').length < 2) errors.value.push('يرجى إدخال اسمك الثنائي بشكل صحيح.')
  
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(form.email)) errors.value.push('يرجى إدخال بريد إلكتروني صحيح.')

  const phoneRegex = /^01[0125][0-9]{8}$/
  if (!phoneRegex.test(form.phone)) errors.value.push('رقم الهاتف غير صحيح، يجب أن يكون رقم مصري.')
  
  if (!form.location) errors.value.push('يرجى اختيار المحافظة.')
  if (form.password.length < 8) errors.value.push('كلمة المرور يجب أن تتكون من 8 أحرف على الأقل.')

  if (errors.value.length === 0) {
    router.push('/auth/verify')
  }
}
</script>
