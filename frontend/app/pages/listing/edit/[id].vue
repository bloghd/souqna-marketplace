<template>
  <div class="max-w-2xl mx-auto space-y-6 pb-20">
    <div class="flex items-center gap-3">
      <button @click="$router.back()" class="p-2 rounded-xl bg-gray-100 hover:bg-gray-200 transition">
        <Icon name="lucide:arrow-right" class="w-5 h-5 text-gray-700" />
      </button>
      <div>
        <h1 class="text-xl font-bold text-gray-900">تعديل الإعلان</h1>
        <p class="text-xs text-gray-500">قم بتحديث تفاصيل إعلانك والصور المعروضة</p>
      </div>
    </div>

    <div v-if="fetching" class="space-y-4">
      <div v-for="i in 4" :key="i" class="h-14 bg-gray-100 rounded-2xl animate-pulse"></div>
    </div>

    <form v-else @submit.prevent="handleUpdate" class="space-y-5 bg-white p-6 rounded-3xl border border-gray-100 shadow-sm">
      <!-- قسم إدارة الصور -->
      <div>
        <div class="flex items-center justify-between mb-2">
          <label class="block text-xs font-semibold text-gray-700">صور الإعلان</label>
          <span class="text-xs text-gray-500">{{ totalImagesCount }} / 5 صور</span>
        </div>

        <!-- الصور المحفوظة مسبقاً -->
        <div v-if="existingImages.length" class="mb-3">
          <p class="text-[11px] text-gray-400 mb-1.5">الصور الحالية على المنصة:</p>
          <div class="flex gap-2.5 overflow-x-auto pb-1">
            <div 
              v-for="img in existingImages" 
              :key="img.id" 
              class="relative w-20 h-20 shrink-0 rounded-xl overflow-hidden border border-gray-200"
            >
              <img :src="img.image" class="w-full h-full object-cover" />
              <span v-if="img.is_primary" class="absolute bottom-1 right-1 bg-primary-600 text-white text-[9px] px-1 py-0.5 rounded">
                الرئيسية
              </span>
              <button 
                type="button" 
                @click="deleteExistingImage(img.id)" 
                :disabled="deletingImageId === img.id"
                class="absolute top-1 left-1 bg-red-600 text-white rounded-full p-1 shadow hover:bg-red-700 transition disabled:opacity-50"
                title="حذف الصورة نهائياً"
              >
                <Icon name="lucide:trash-2" class="w-3 h-3" />
              </button>
            </div>
          </div>
        </div>

        <!-- الصور الجديدة المختارة للتعديل -->
        <div v-if="previewNewUrls.length" class="mb-3">
          <p class="text-[11px] text-primary-600 font-medium mb-1.5">صور جديدة بانتظار الحفظ:</p>
          <div class="flex gap-2.5 overflow-x-auto pb-1">
            <div 
              v-for="(url, idx) in previewNewUrls" 
              :key="idx" 
              class="relative w-20 h-20 shrink-0 rounded-xl overflow-hidden border-2 border-primary-200"
            >
              <img :src="url" class="w-full h-full object-cover" />
              <button 
                type="button" 
                @click="removeNewImage(idx)" 
                class="absolute top-1 left-1 bg-red-600 text-white rounded-full p-1 shadow hover:bg-red-700 transition"
              >
                <Icon name="lucide:x" class="w-3 h-3" />
              </button>
            </div>
          </div>
        </div>

        <!-- زر إضافة صور جديدة إذا كان الإجمالي أقل من 5 -->
        <div 
          v-if="totalImagesCount < 5"
          class="border-2 border-dashed border-gray-200 rounded-xl p-4 text-center hover:bg-gray-50 transition relative cursor-pointer"
        >
          <input 
            type="file" 
            multiple 
            accept="image/png, image/jpeg, image/webp" 
            @change="handleNewFiles" 
            class="absolute inset-0 w-full h-full opacity-0 cursor-pointer" 
          />
          <Icon name="lucide:image-plus" class="w-6 h-6 text-gray-400 mx-auto mb-1" />
          <p class="text-xs text-gray-600 font-medium">اضغط لإضافة صور جديدة للإعلان</p>
        </div>
      </div>

      <div>
        <label class="block text-xs font-semibold text-gray-700 mb-1.5">عنوان الإعلان</label>
        <input
          v-model="form.title"
          type="text"
          required
          class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-primary-500"
        />
      </div>

      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-xs font-semibold text-gray-700 mb-1.5">السعر (ج.م)</label>
          <input
            v-model="form.price"
            type="number"
            required
            class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
        <div>
          <label class="block text-xs font-semibold text-gray-700 mb-1.5">الحالة</label>
          <select
            v-model="form.condition"
            class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="جديد">جديد</option>
            <option value="مستعمل">مستعمل</option>
          </select>
        </div>
      </div>

      <div>
        <label class="block text-xs font-semibold text-gray-700 mb-1.5">المدينة / الموقع</label>
        <input
          v-model="form.location"
          type="text"
          required
          class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-primary-500"
        />
      </div>

      <div>
        <label class="block text-xs font-semibold text-gray-700 mb-1.5">الوصف التفصيلي</label>
        <textarea
          v-model="form.description"
          rows="4"
          required
          class="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-3 text-sm outline-none focus:ring-2 focus:ring-primary-500 resize-none"
        ></textarea>
      </div>

      <div v-if="errorMsg" class="p-3 bg-red-50 text-red-600 text-xs rounded-xl">
        {{ errorMsg }}
      </div>

      <div class="flex gap-3 pt-3">
        <BaseButton variant="outline" type="button" @click="$router.back()" class="flex-1">إلغاء</BaseButton>
        <BaseButton type="submit" :disabled="saving" class="flex-1">
          {{ saving ? 'جاري الحفظ...' : 'حفظ التغييرات' }}
        </BaseButton>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: ['auth'] })
useHead({ title: 'تعديل الإعلان' })

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const { getApiBaseUrl } = useApi()

const listingId = route.params.id as string
const fetching = ref(true)
const saving = ref(false)
const errorMsg = ref('')
const deletingImageId = ref<number | null>(null)

const existingImages = ref<Array<{ id: number; image: string; is_primary: boolean }>>([])
const newFiles = ref<File[]>([])
const previewNewUrls = ref<string[]>([])

const form = reactive({
  title: '',
  price: '',
  condition: 'مستعمل',
  location: '',
  description: ''
})

const totalImagesCount = computed(() => {
  return existingImages.value.length + newFiles.value.length
})

const fetchListingData = async () => {
  fetching.value = true
  try {
    const apiBase = getApiBaseUrl()
    const res = await $fetch<{ success: boolean; data: any }>(`${apiBase}/listings/${listingId}/`)
    if (res.success && res.data) {
      const data = res.data
      form.title = data.title || ''
      form.price = data.price || ''
      form.condition = data.condition || 'مستعمل'
      form.location = data.location || ''
      form.description = data.description || ''
      existingImages.value = data.images || []
    }
  } catch (err: any) {
    errorMsg.value = 'تعذر تحميل بيانات الإعلان'
  } finally {
    fetching.value = false
  }
}

const handleNewFiles = (e: Event) => {
  const target = e.target as HTMLInputElement
  if (!target.files) return

  const incoming = Array.from(target.files)
  for (const f of incoming) {
    if (totalImagesCount.value >= 5) break
    newFiles.value.push(f)
    previewNewUrls.value.push(URL.createObjectURL(f))
  }
  target.value = ''
}

const removeNewImage = (idx: number) => {
  if (previewNewUrls.value[idx]) {
    URL.revokeObjectURL(previewNewUrls.value[idx])
  }
  newFiles.value.splice(idx, 1)
  previewNewUrls.value.splice(idx, 1)
}

const deleteExistingImage = async (imageId: number) => {
  if (!confirm('هل أنت متأكد من رغبتك في حذف هذه الصورة؟')) return

  deletingImageId.value = imageId
  try {
    const apiBase = getApiBaseUrl()
    const res = await $fetch<{ success: boolean }>(`${apiBase}/listings/images/${imageId}/delete/`, {
      method: 'DELETE',
      headers: {
        Authorization: `Bearer ${authStore.token}`
      }
    })

    if (res.success) {
      existingImages.value = existingImages.value.filter(img => img.id !== imageId)
      // إذا لم تبق سوى صورة واحدة نجعلها رئيسية في الواجهة
      if (existingImages.value.length > 0 && !existingImages.value.some(i => i.is_primary)) {
        existingImages.value[0].is_primary = true
      }
    }
  } catch (err: any) {
    alert(err?.data?.message || 'فشل حذف الصورة')
  } finally {
    deletingImageId.value = null
  }
}

const handleUpdate = async () => {
  saving.value = true
  errorMsg.value = ''

  try {
    const apiBase = getApiBaseUrl()
    const formData = new FormData()
    formData.append('title', form.title)
    formData.append('price', form.price)
    formData.append('condition', form.condition)
    formData.append('location', form.location)
    formData.append('description', form.description)

    newFiles.value.forEach(file => {
      formData.append('images', file)
    })

    const res = await $fetch<{ success: boolean; message: string }>(`${apiBase}/listings/${listingId}/update/`, {
      method: 'PUT',
      body: formData,
      headers: {
        Authorization: `Bearer ${authStore.token}`
      }
    })

    if (res.success) {
      alert('تم تحديث الإعلان بنجاح!')
      router.push('/dashboard')
    } else {
      errorMsg.value = res.message || 'فشل تحديث الإعلان'
    }
  } catch (err: any) {
    errorMsg.value = err?.data?.message || 'تعذر حفظ التعديلات'
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  fetchListingData()
})

onUnmounted(() => {
  previewNewUrls.value.forEach(url => URL.revokeObjectURL(url))
})
</script>
