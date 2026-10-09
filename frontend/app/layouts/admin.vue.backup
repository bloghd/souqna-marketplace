<template>
  <div class="min-h-screen bg-gray-900 flex text-gray-100" dir="rtl">
    <!-- شريط الإدارة الجانبي -->
    <aside class="w-64 bg-gray-950 border-e border-gray-800 p-4 hidden md:flex flex-col">
      <div class="flex items-center gap-2 mb-8 px-2 text-primary-500">
        <Icon name="lucide:shield-half" class="w-8 h-8" />
        <span class="text-xl font-bold text-white">إدارة سوقنا</span>
      </div>
      <nav class="flex flex-col gap-2 flex-1">
        <NuxtLink to="/admin" class="flex items-center gap-3 px-3 py-2.5 rounded-lg bg-gray-800 text-white"><Icon name="lucide:activity" class="w-5 h-5" /> الإحصائيات</NuxtLink>
        <button class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-gray-400 hover:text-white hover:bg-gray-800/50"><Icon name="lucide:users" class="w-5 h-5" /> المستخدمين</button>
        <button class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-gray-400 hover:text-white hover:bg-gray-800/50"><Icon name="lucide:list" class="w-5 h-5" /> الإعلانات</button>
        <button class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-gray-400 hover:text-white hover:bg-gray-800/50"><Icon name="lucide:alert-octagon" class="w-5 h-5" /> البلاغات</button>
      </nav>
      <NuxtLink to="/" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-gray-400 hover:text-white mt-auto"><Icon name="lucide:external-link" class="w-5 h-5" /> العودة للموقع</NuxtLink>
    </aside>
    
    <!-- محتوى الإدارة -->
    <main class="flex-1 p-6 overflow-y-auto">
      <slot />
    </main>
  </div>
</template>
