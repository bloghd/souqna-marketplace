import { useAuthStore } from '~/stores/authStore'

export const getApiBaseUrl = () => {
  const config = useRuntimeConfig()
  return config.public.apiBase || 'https://raafat.pythonanywhere.com/api/v1'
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
