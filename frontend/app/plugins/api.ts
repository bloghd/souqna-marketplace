export default defineNuxtPlugin((nuxtApp) => {
  const api = $fetch.create({
    onRequest({ request, options, error }) {
      // جلب التوكن من الكوكيز
      const token = useCookie('token').value
      if (token) {
        // إرفاق التوكن في هيدر الطلب كـ VIP Pass
        options.headers = options.headers || {}
        // @ts-ignore
        options.headers.Authorization = `Bearer ${token}`
      }
    }
  })
  
  // استبدال $fetch الافتراضي بالنسخة المعدلة
  globalThis.$fetch = api
})
