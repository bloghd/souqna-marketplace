<script setup lang="ts">
// إعادة توجيه تلقائية إلى صفحة البحث/الاستكشاف أو الرئيسية في حال الدخول لمسار /category/ مباشرة
await navigateTo('/search', { replace: true })
</script>

<template>
  <div class="min-h-screen flex items-center justify-center">
    <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-emerald-600"></div>
  </div>
</template>
