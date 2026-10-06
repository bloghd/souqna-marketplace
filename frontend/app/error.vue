<template>
  <div class="min-h-screen flex flex-col items-center justify-center bg-gray-50 p-6 text-center" dir="rtl">
    <div class="w-24 h-24 bg-red-50 text-red-500 rounded-full flex items-center justify-center mb-6 shadow-sm">
      <Icon name="lucide:alert-triangle" class="w-12 h-12" />
    </div>
    <h1 class="text-6xl font-bold text-gray-900 mb-4">{{ error?.statusCode || 500 }}</h1>
    <h2 class="text-2xl font-bold text-gray-800 mb-2">عذراً، حدث خطأ ما!</h2>
    <p class="text-gray-500 mb-8 max-w-md">
      {{ errorMessage }}
    </p>
    <button @click="handleError" class="bg-primary-600 text-white px-8 py-3 rounded-xl font-bold hover:bg-primary-700 transition-colors shadow-sm">
      العودة للرئيسية
    </button>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps({
  error: Object
})

const errorMessage = computed(() => {
  if (props.error?.statusCode === 404) return 'الصفحة التي تبحث عنها غير موجودة أو تم حذفها.'
  if (props.error?.statusCode === 401) return 'انتهت جلستك، يرجى تسجيل الدخول مرة أخرى.'
  return 'حدث خطأ غير متوقع في النظام، المهندسون يعملون على حله الآن.'
})

const handleError = () => clearError({ redirect: '/' })
</script>
