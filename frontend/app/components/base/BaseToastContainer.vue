<template>
  <div class="fixed top-5 start-5 z-[9999] flex flex-col gap-2.5 max-w-sm w-full pointer-events-none">
    <TransitionGroup
      enter-active-class="transition duration-300 ease-out"
      enter-from-class="transform -translate-y-4 opacity-0 scale-95"
      enter-to-class="transform translate-y-0 opacity-100 scale-100"
      leave-active-class="transition duration-200 ease-in"
      leave-from-class="transform translate-y-0 opacity-100 scale-100"
      leave-to-class="transform -translate-y-2 opacity-0 scale-95"
    >
      <div
        v-for="toast in toasts"
        :key="toast.id"
        @click="handleClick(toast)"
        class="pointer-events-auto flex items-start gap-3 p-3.5 rounded-2xl shadow-xl border backdrop-blur-md transition-all cursor-pointer select-none"
        :class="getStyleClasses(toast.type)"
      >
        <!-- أيقونة النوع -->
        <div class="shrink-0 mt-0.5">
          <Icon :name="getIconName(toast.type)" class="w-5 h-5" />
        </div>

        <!-- النصوص -->
        <div class="flex-1 min-w-0">
          <h4 v-if="toast.title" class="font-bold text-sm leading-snug mb-0.5">
            {{ toast.title }}
          </h4>
          <p class="text-xs leading-relaxed opacity-95">
            {{ toast.message }}
          </p>
        </div>

        <!-- زر الإغلاق -->
        <button
          @click.stop="dismiss(toast.id)"
          class="shrink-0 text-current opacity-60 hover:opacity-100 transition p-1"
          aria-label="إغلاق التنبيه"
        >
          <Icon name="lucide:x" class="w-4 h-4" />
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup lang="ts">
import { useToast, type ToastItem } from '~/composables/useToast'

const router = useRouter()
const { toasts, dismiss } = useToast()

function handleClick(toast: ToastItem) {
  if (toast.actionUrl) {
    router.push(toast.actionUrl)
    dismiss(toast.id)
  }
}

function getStyleClasses(type: ToastItem['type']) {
  switch (type) {
    case 'success':
      return 'bg-emerald-600/95 text-white border-emerald-500 shadow-emerald-900/20'
    case 'error':
      return 'bg-rose-600/95 text-white border-rose-500 shadow-rose-900/20'
    case 'warning':
      return 'bg-amber-500/95 text-white border-amber-400 shadow-amber-900/20'
    case 'info':
    default:
      return 'bg-gray-900/95 text-white border-gray-700 shadow-black/30'
  }
}

function getIconName(type: ToastItem['type']) {
  switch (type) {
    case 'success':
      return 'lucide:check-circle-2'
    case 'error':
      return 'lucide:alert-circle'
    case 'warning':
      return 'lucide:alert-triangle'
    case 'info':
    default:
      return 'lucide:message-square'
  }
}
</script>
