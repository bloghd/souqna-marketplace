<template>
  <div class="max-w-md mx-auto mt-10 bg-white p-8 rounded-2xl shadow-sm border border-gray-100 text-center">
    <div class="w-16 h-16 bg-blue-50 text-blue-500 rounded-full flex items-center justify-center mx-auto mb-4">
      <Icon name="lucide:shield-check" class="w-8 h-8" />
    </div>
    <h1 class="text-2xl font-bold text-gray-900 mb-2">تأكيد رقم الهاتف</h1>
    <p class="text-gray-500 mb-6 text-sm">أرسلنا كود مكون من 4 أرقام إلى رقم هاتفك.</p>

    <form @submit.prevent="$router.push('/dashboard')" class="space-y-6">
      <div class="flex justify-center gap-3" dir="ltr">
        <input v-for="i in 4" :key="i" type="text" maxlength="1" class="w-14 h-14 text-center text-2xl font-bold bg-gray-50 border border-gray-200 rounded-xl focus:border-primary-500 focus:bg-white outline-none" />
      </div>
      <BaseButton type="submit" block>تأكيد الحساب</BaseButton>
    </form>
  </div>
</template>
<script setup lang="ts">
definePageMeta({ middleware: ['guest'] })
useHead({ title: 'تأكيد الحساب' })
</script>
