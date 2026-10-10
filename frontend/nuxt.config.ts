export default defineNuxtConfig({
  nitro: {
    experimental: {
      websocket: false
    }
  },
  vite: {
    server: {
      watch: {
        usePolling: true
      },
      hmr: {
        clientPort: 3000
      }
    }
  },
  compatibilityDate: '2024-04-03',
  routeRules: {
    '/api/listings/**': { proxy: 'http://127.0.0.1:8000/api/v1/listings/**' },
    '/api/categories/**': { proxy: 'http://127.0.0.1:8000/api/v1/categories/**' },
    '/api/search/**': { proxy: 'http://127.0.0.1:8000/api/v1/search/**' },
    '/api/category-listings/**': { proxy: 'http://127.0.0.1:8000/api/v1/category-listings/**' },
    '/api/auth/**': { proxy: 'http://127.0.0.1:8000/api/v1/auth/**' },
    '/api/chat/**': { proxy: 'http://127.0.0.1:8000/api/v1/chat/**' }
  },
  devtools: { enabled: false },
  
  css: ['~/assets/css/main.css'],
  
  modules: [
    '@pinia/nuxt',
    '@nuxt/eslint',
    '@nuxtjs/tailwindcss',
    '@nuxtjs/google-fonts',
    '@nuxt/icon',
    '@vueuse/nuxt'
  ],

  googleFonts: {
    families: { Cairo: [400, 500, 600, 700] },
    display: 'swap',
    download: true,
  },

  app: {
    head: {
      htmlAttrs: { dir: 'rtl', lang: 'ar' },
      titleTemplate: '%s - سوقنا',
      title: 'سوقنا | المنصة الأولى للإعلانات المبوبة',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover' },
        { name: 'theme-color', content: '#059669' }
      ],
      link: [
        { rel: 'manifest', href: '/manifest.json' }
      ]
    }
  },

  typescript: { typeCheck: false },

  runtimeConfig: {
    apiSecret: process.env.NUXT_API_SECRET || '', 
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'https://raafat.pythonanywhere.com/api/v1',
      appName: process.env.NUXT_PUBLIC_APP_NAME || 'Souqna'
    }
  }
})
