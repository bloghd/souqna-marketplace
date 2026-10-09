<template>
  <div class="space-y-3">
    <!-- الصورة الرئيسية -->
    <div class="aspect-[4/3] md:aspect-video bg-gray-100 rounded-2xl overflow-hidden relative border border-gray-200">
      <img :src="images[active]" @error="$event.target.src = '/placeholder.svg'" class="w-full h-full object-cover transition-opacity duration-300" />
      <div class="absolute bottom-3 end-3 bg-black/60 text-white text-xs px-2.5 py-1 rounded-lg backdrop-blur-sm font-medium">
        {{ active + 1 }} / {{ images.length }}
      </div>
    </div>
    <!-- الصور المصغرة -->
    <div class="flex gap-2 overflow-x-auto pb-2 snap-x hide-scrollbar">
      <button 
        v-for="(img, idx) in images" 
        :key="idx"
        @click="active = idx"
        class="relative w-20 h-20 shrink-0 rounded-xl overflow-hidden border-2 transition-all snap-start"
        :class="active === idx ? 'border-primary-500' : 'border-transparent opacity-70 hover:opacity-100'"
      >
        <img :src="img" @error="$event.target.src = '/placeholder.svg'" class="w-full h-full object-cover" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{ images: string[] }>()
const active = ref(0)
</script>

<style scoped>
.hide-scrollbar::-webkit-scrollbar { display: none; }
.hide-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
</style>
