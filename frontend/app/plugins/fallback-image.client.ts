export default defineNuxtPlugin((nuxtApp) => {
  nuxtApp.vueApp.directive('fallback', {
    mounted(el: HTMLImageElement, binding) {
      const fallbackSrc = binding.value || '/placeholder.svg'
      el.addEventListener('error', () => {
        if (el.src !== fallbackSrc && !el.src.endsWith(fallbackSrc)) {
          el.src = fallbackSrc
        }
      })
    }
  })
})
