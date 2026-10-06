import { defineStore } from 'pinia'

export const useAuthStore = defineStore('auth', () => {
  const token = useCookie<string | null>('token', {
    maxAge: 60 * 60 * 24 * 7,
    sameSite: 'lax',
    secure: process.env.NODE_ENV === 'production'
  })
  
  const userCookie = useCookie<any>('user_data', {
    maxAge: 60 * 60 * 24 * 7,
    sameSite: 'lax',
    secure: process.env.NODE_ENV === 'production'
  })

  const user = ref<any>(userCookie.value || null)
  const loading = ref(false)

  // دعم كلا الاسمين لمنع أي تعارض في الصفحات
  const isAuthenticated = computed(() => !!token.value)
  const isLoggedIn = computed(() => !!token.value)

  async function login(credentials: any) {
    loading.value = true
    try {
      const res = await $fetch<{success: boolean, data: {user: any, token: string}, message?: string}>('/api/auth/login', {
        method: 'POST',
        body: credentials
      })
      if (res.success && res.data?.token) {
        token.value = res.data.token
        user.value = res.data.user
        userCookie.value = res.data.user
      } else {
        throw new Error(res.message || 'بيانات الدخول غير صحيحة')
      }
    } catch (error: any) {
      throw error.response?._data?.message || error.message || 'خطأ في تسجيل الدخول. تأكد من البيانات.'
    } finally {
      loading.value = false
    }
  }

  function logout() {
    user.value = null
    token.value = null
    userCookie.value = null
    navigateTo('/auth/login')
  }

  return { user, token, loading, isAuthenticated, isLoggedIn, login, logout }
})
