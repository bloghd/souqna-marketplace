export default defineNuxtRouteMiddleware((to, from) => {
  const authStore = useAuthStore()
  if (!authStore.isLoggedIn) {
    // حفظ المسار الذي كان المستخدم يحاول الذهاب إليه
    return navigateTo(`/auth/login?redirect=${encodeURIComponent(to.fullPath)}`)
  }
})
