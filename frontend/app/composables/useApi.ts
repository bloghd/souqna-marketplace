export const getApiBaseUrl = () => {
  if (process.client) {
    const host = window.location.hostname
    return `http://${host}:8000/api/v1`
  }
  return process.env.NUXT_PUBLIC_API_BASE || 'http://127.0.0.1:8000/api/v1'
}

export const useApi = () => {
  const authStore = useAuthStore()

  return $fetch.create({
    baseURL: getApiBaseUrl(),
    onRequest({ options }) {
      if (authStore.token) {
        options.headers = {
          ...options.headers,
          Authorization: `Bearer ${authStore.token}`
        }
      }
    },
    onResponseError({ response }) {
      if (response.status === 401) {
        authStore.logout(false)
      }
    }
  })
}
