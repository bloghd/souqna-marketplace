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

  const isAuthenticated = computed(() => !!token.value)
  const isLoggedIn = computed(() => !!token.value)

  function setAuth(userData: any, authToken: string) {
    token.value = authToken
    user.value = userData
    userCookie.value = userData
  }

  async function login(credentials: any) {
    loading.value = true
    try {
      const api = useApi()
      const res = await api<any>('/auth/login/', {
        method: 'POST',
        body: credentials
      })
      if (res.success && (res.data?.token || res.data?.access || res.token)) {
        const authToken = res.data?.token || res.data?.access || res.token
        const authUserData = res.data?.user || res.user || {}
        setAuth(authUserData, authToken)
        return res
      } else {
        throw new Error(res.message || 'بيانات الدخول غير صحيحة')
      }
    } catch (error: any) {
      throw error.data?.message || error.response?._data?.message || error.message || 'خطأ في تسجيل الدخول. تأكد من البيانات.'
    } finally {
      loading.value = false
    }
  }

  function logout(redirect = true) {
    user.value = null
    token.value = null
    userCookie.value = null
    if (redirect && process.client) {
      navigateTo('/auth/login')
    }
  }

  function handleAuthError() {
    logout(true)
  }

  return {
    user,
    token,
    loading,
    isAuthenticated,
    isLoggedIn,
    setAuth,
    login,
    logout,
    handleAuthError
  }
})
