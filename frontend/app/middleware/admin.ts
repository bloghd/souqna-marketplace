export default defineNuxtRouteMiddleware((to, from) => {
  const authStore = useAuthStore()

  // إذا لم يكن مسجلاً الدخول أصلاً، يتم توجيهه لتسجيل الدخول
  if (!authStore.isAuthenticated) {
    return navigateTo('/auth/login')
  }

  // إذا كان مسجلاً ولكنه ليس مشرفاً، يتم منعه وتوجيهه للرئيسية
  const user = authStore.user as any
  if (!user || (!user.is_staff && !user.is_superuser)) {
    return navigateTo('/')
  }
})
