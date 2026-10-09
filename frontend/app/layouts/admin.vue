<template>
  <div class="min-h-screen bg-gray-900 flex text-gray-100" dir="rtl">
    <!-- شريط الإدارة الجانبي -->
    <aside class="w-64 bg-gray-950 border-e border-gray-800 p-4 hidden md:flex flex-col">
      <div class="flex items-center gap-2 mb-8 px-2 text-emerald-500">
        <Icon name="lucide:shield-check" class="w-8 h-8" />
        <div>
          <span class="text-xl font-bold text-white block">إدارة سوقنا</span>
          <span class="text-[11px] text-gray-400">لوحة التحكم المركزية</span>
        </div>
      </div>
      
      <nav class="flex flex-col gap-2 flex-1">
        <NuxtLink to="/admin" class="flex items-center gap-3 px-3 py-2.5 rounded-xl bg-emerald-600/20 text-emerald-400 border border-emerald-500/30">
          <Icon name="lucide:layout-dashboard" class="w-5 h-5" />
          <span class="font-medium text-sm">لوحة التحكم العامة</span>
        </NuxtLink>
      </nav>

      <NuxtLink to="/" class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-gray-400 hover:text-white hover:bg-gray-800/60 mt-auto transition-colors">
        <Icon name="lucide:arrow-right" class="w-5 h-5" />
        <span class="text-sm">العودة للمتجر</span>
      </NuxtLink>
    </aside>

    <!-- محتوى الإدارة -->
    <main class="flex-1 p-6 md:p-8 overflow-y-auto">
      <slot />
    </main>
  </div>
</template>
