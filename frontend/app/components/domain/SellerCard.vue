<template>
  <NuxtLink
    :to="sellerId ? `/seller/${sellerId}` : '#'"
    class="block bg-white p-5 rounded-2xl border hover:border-primary-300 transition border-gray-100 shadow-sm"
  >
    <div class="flex items-center gap-3 mb-5">
      <img
        :src="seller?.avatar || 'https://ui-avatars.com/api/?name=' + encodeURIComponent(seller?.name || 'مستخدم') + '&background=10b981&color=fff'"
        class="w-14 h-14 rounded-full border border-gray-200 object-cover"
      />
      <div>
        <div class="flex items-center gap-1.5">
          <h3 class="font-bold text-gray-900">{{ seller?.name || 'مستخدم سوقنا' }}</h3>
          <Icon v-if="seller?.isVerified" name="lucide:badge-check" class="w-5 h-5 text-blue-500" />
        </div>
        <p class="text-xs text-gray-500 flex items-center gap-1 mt-1">
          <Icon name="lucide:calendar" class="w-3.5 h-3.5" />
          <span>عضو منذ {{ seller?.joinDate || 'فترة قريبة' }}</span>
        </p>
      </div>
    </div>

    <div class="grid grid-cols-2 gap-3 bg-gray-50 p-3 rounded-xl mb-5">
      <div class="text-center border-e border-gray-200">
        <div class="flex items-center justify-center gap-1 text-amber-500 font-bold">
          <Icon name="lucide:star" class="w-4 h-4 fill-current" />
          {{ seller?.rating || '0.0' }}
        </div>
        <span class="text-[10px] text-gray-500">التقييم العام</span>
      </div>
      <div class="text-center">
        <div class="text-sm font-bold text-gray-700">{{ seller?.responseTime || 'خلال ساعات' }}</div>
        <span class="text-[10px] text-gray-500">سرعة الرد</span>
      </div>
    </div>

    <BaseButton block variant="outline">
      <Icon name="lucide:user" class="w-5 h-5 me-2" />
      عرض كل إعلانات البائع
    </BaseButton>
  </NuxtLink>
</template>

<script setup lang="ts">
const props = defineProps<{ seller: any }>()

const sellerId = computed(() => {
  return props.seller?.id || props.seller?.pk || (typeof props.seller === 'number' ? props.seller : null)
})
</script>
