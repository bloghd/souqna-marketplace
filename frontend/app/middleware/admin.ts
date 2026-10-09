export default defineNuxtRouteMiddleware((to, from) => {
  const authStore = useAuthStore()

  if (!authStore.isAuthenticated && !authStore.token) {
    return navigateTo('/auth/login')
  }

  const user = authStore.user
  const hasAdminRole = Boolean(
    user?.isAdmin || 
    user?.is_staff || 
    user?.is_superuser
  )

  if (!hasAdminRole) {
    return navigateTo('/')
  }
})
