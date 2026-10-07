<template>
  <div class="max-w-3xl mx-auto space-y-6">
    <div class="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm flex items-center justify-between">
      <div class="flex items-center gap-4">
        <div class="w-12 h-12 bg-primary-50 text-primary-600 rounded-full flex items-center justify-center shrink-0">
          <Icon name="lucide:pencil" class="w-6 h-6" />
        </div>
        <div>
          <h1 class="text-2xl font-bold text-gray-900">تعديل الإعلان</h1>
          <p class="text-gray-500 text-sm">قم بتحديث تفاصيل إعلانك والصور المعروضة</p>
        </div>
      </div>
      <BaseButton variant="outline" size="sm" @click="$router.back()">
        <Icon name="lucide:arrow-right" class="w-4 h-4 ml-1" />
        رجوع
      </BaseButton>
    </div>

    <div v-if="fetching" class="bg-white p-12 rounded-2xl border border-gray-100 text-center">
      <div class="animate-spin w-8 h-8 border-4 border-primary-500 border-t-transparent rounded-full mx-auto mb-3"></div>
      <p class="text-gray-500 text-sm">جاري تحميل بيانات الإعلان...</p>
    </div>

    <form v-else @submit.prevent="handleUpdate" class="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm space-y-6">

      <!-- إدارة الصور -->
      <div>
        <div class="flex items-center justify-between mb-2">
          <label class="block text-sm font-bold text-gray-900">صور الإعلان</label>
          <span class="text-xs text-gray-500">{{ totalImagesCount }} / 5 صور</span>
        </div>

        <!-- الصور الحالية في السيرفر -->
        <div v-if="existingImages.length" class="mb-4">
          <p class="text-xs text-gray-400 mb-2">الصور الحالية على المنصة:</p>
          <div class="flex gap-3 overflow-x-auto pb-2">
            <div
              v-for="img in existingImages"
              :key="img.id"
              class="relative w-24 h-24 shrink-0 rounded-xl overflow-hidden border border-gray-200 shadow-sm group"
            >
              <img :src="img.image" class="w-full h-full object-cover" />
              <button
                type="button"
                @click="deleteExistingImage(img.id)"
                :disabled="deletingImageId === img.id"
                class="absolute top-1 left-1 bg-red-600 text-white rounded-full p-1 opacity-90 hover:opacity-100 shadow transition"
                title="حذف الصورة"
              >
                <Icon name="lucide:trash-2" class="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>

        <!-- إضافة صور جديدة -->
        <div
          v-if="totalImagesCount < 5"
          class="border-2 border-dashed border-gray-300 rounded-xl p-6 text-center hover:bg-gray-50 transition-colors relative cursor-pointer"
        >
          <input
            type="file"
            multiple
            accept="image/png, image/jpeg, image/webp"
            @change="handleNewFiles"
            class="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
          />
          <Icon name="lucide:image-plus" class="w-8 h-8 text-gray-400 mx-auto mb-1" />
          <p class="text-gray-600 text-sm font-medium">اضغط لإضافة صور جديدة</p>
          <p class="text-xs text-gray-400">متبقي لك {{ 5 - totalImagesCount }} صور كحد أقصى</p>
        </div>

        <!-- معاينة الصور الجديدة المحددة -->
        <div v-if="previewNewUrls.length" class="flex gap-3 mt-3 overflow-x-auto pb-2">
          <div
            v-for="(url, i) in previewNewUrls"
            :key="i"
            class="relative w-24 h-24 shrink-0 rounded-xl overflow-hidden border border-primary-200 shadow-sm"
          >
            <img :src="url" class="w-full h-full object-cover" />
            <button
              type="button"
              @click="removeNewImage(i)"
              class="absolute top-1 left-1 bg-red-600 text-white rounded-full p-1 opacity-90 hover:opacity-100 shadow"
            >
              <Icon name="lucide:x" class="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>

      <!-- البيانات النصية -->
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div class="md:col-span-2">
          <label class="block text-sm font-bold text-gray-900 mb-2">عنوان الإعلان *</label>
          <input v-model="form.title" type="text" required class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
        </div>

        <div>
          <label class="block text-sm font-bold text-gray-900 mb-2">السعر (ج.م) *</label>
          <input v-model="form.price" type="number" required class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
        </div>

        <div>
          <label class="block text-sm font-bold text-gray-900 mb-2">الحالة *</label>
          <select v-model="form.condition" required class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none">
            <option value="جديد">جديد</option>
            <option value="مستعمل">مستعمل</option>
          </select>
        </div>

        <div class="md:col-span-2">
          <label class="block text-sm font-bold text-gray-900 mb-2">المدينة / الموقع *</label>
          <input v-model="form.location" type="text" required class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
        </div>

        <div class="md:col-span-2">
          <label class="block text-sm font-bold text-gray-900 mb-2">الوصف التفصيلي *</label>
          <textarea v-model="form.description" rows="4" required class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none resize-none"></textarea>
        </div>
      </div>

      <div v-if="errorMsg" class="p-3 bg-red-50 text-red-700 text-sm rounded-lg border border-red-100">
        {{ errorMsg }}
      </div>

      <div class="flex justify-end gap-3 pt-4 border-t border-gray-100">
        <BaseButton variant="outline" type="button" @click="$router.back()">إلغاء</BaseButton>
        <BaseButton type="submit" :loading="saving">حفظ التغييرات</BaseButton>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: ['auth'] })
useHead({ title: 'تعديل الإعلان - سوقنا' })

const route = useRoute()
const router = useRouter()
const api = useApi()
const listingId = computed(() => route.params.id)

const fetching = ref(true)
const saving = ref(false)
const errorMsg = ref('')
const deletingImageId = ref<number | null>(null)

const existingImages = ref<any[]>([])
const newFiles = ref<File[]>([])
const previewNewUrls = ref<string[]>([])

const totalImagesCount = computed(() => existingImages.value.length + newFiles.value.length)

const form = reactive({
  title: '',
  price: '',
  condition: 'مستعمل',
  location: '',
  description: ''
})

const fetchListingData = async () => {
  fetching.value = true
  errorMsg.value = ''
  try {
    const res = await api<any>(`/listings/${listingId.value}/`)
    const data = res?.data || res
    if (data) {
      form.title = data.title || ''
      form.price = data.price !== undefined ? String(data.price) : ''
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
    await api(`/listings/images/${imageId}/delete/`, {
      method: 'DELETE'
    })
    existingImages.value = existingImages.value.filter(img => img.id !== imageId)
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
    const formData = new FormData()
    formData.append('title', form.title)
    formData.append('price', form.price)
    formData.append('condition', form.condition)
    formData.append('location', form.location)
    formData.append('description', form.description)

    newFiles.value.forEach(file => {
      formData.append('images', file)
    })

    const res = await api<any>(`/listings/${listingId.value}/update/`, {
      method: 'POST',
      body: formData
    })

    if (res?.success || res?.id) {
      alert('تم حفظ التعديلات بنجاح!')
      router.push('/dashboard')
    } else {
      errorMsg.value = res?.message || 'تعذر حفظ التعديلات'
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
