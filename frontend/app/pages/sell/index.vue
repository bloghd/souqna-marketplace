<template>
  <div class="max-w-3xl mx-auto space-y-6">
    <div class="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4">
      <div class="w-12 h-12 bg-primary-50 text-primary-600 rounded-full flex items-center justify-center shrink-0">
        <Icon name="lucide:plus-circle" class="w-6 h-6" />
      </div>
      <div>
        <h1 class="text-2xl font-bold text-gray-900">أضف إعلاناً جديداً</h1>
        <p class="text-gray-500 text-sm">أدخل تفاصيل منتجك وصوراً واضحة لجذب المشترين</p>
      </div>
    </div>

    <form @submit.prevent="submitListing" class="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm space-y-6">

      <!-- الصور -->
      <div>
        <div class="flex items-center justify-between mb-2">
          <label class="block text-sm font-bold text-gray-900">صور المنتج (الحد الأقصى 5 صور) *</label>
          <span class="text-xs text-gray-500">{{ selectedFiles.length }} / 5 صور محددة</span>
        </div>

        <div 
          v-if="selectedFiles.length < 5"
          class="border-2 border-dashed border-gray-300 rounded-xl p-8 text-center hover:bg-gray-50 transition-colors relative cursor-pointer"
        >
          <input 
            type="file" 
            multiple 
            accept="image/png, image/jpeg, image/webp" 
            @change="handleFileUpload" 
            class="absolute inset-0 w-full h-full opacity-0 cursor-pointer" 
          />
          <Icon name="lucide:image-plus" class="w-10 h-10 text-gray-400 mx-auto mb-2" />
          <p class="text-gray-600 text-sm font-medium">اضغط هنا لاختيار الصور أو قم بالسحب والإفلات</p>
          <p class="text-xs text-gray-400 mt-1">الامتدادات المدعومة: JPG, PNG, WEBP (حجم أقصى 5MB لكل صورة)</p>
        </div>

        <!-- معاينة الصور مع زر الحذف وشارة الصورة الرئيسية -->
        <div v-if="previewUrls.length" class="flex gap-3 mt-4 overflow-x-auto pb-2">
          <div 
            v-for="(url, i) in previewUrls" 
            :key="i" 
            class="relative w-24 h-24 shrink-0 rounded-xl overflow-hidden border border-gray-200 shadow-sm group"
          >
            <img :src="url" class="w-full h-full object-cover" />
            
            <!-- شارة الصورة الرئيسية -->
            <span 
              v-if="i === 0" 
              class="absolute bottom-1 right-1 bg-primary-600/90 text-white text-[10px] font-bold px-1.5 py-0.5 rounded shadow"
            >
              الرئيسية
            </span>

            <!-- زر حذف الصورة الفردية -->
            <button 
              type="button" 
              @click.stop="removeSelectedImage(i)" 
              class="absolute top-1 left-1 bg-red-600 text-white rounded-full p-1 opacity-90 hover:opacity-100 transition shadow"
              title="إزالة هذه الصورة"
            >
              <Icon name="lucide:x" class="w-3.5 h-3.5" />
            </button>
          </div>
        </div>

        <div v-if="imageError" class="text-xs text-red-500 mt-2 font-medium">
          {{ imageError }}
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div class="md:col-span-2">
          <label class="block text-sm font-bold text-gray-900 mb-2">عنوان الإعلان *</label>
          <input v-model="form.title" type="text" required placeholder="مثال: ايفون 15 برو ماكس كسر زيرو" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
        </div>

        <div>
          <label class="block text-sm font-bold text-gray-900 mb-2">القسم *</label>
          <select v-model="form.categoryId" required class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none">
            <option value="" disabled>اختر القسم</option>
            <option v-for="cat in categoryStore.categories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-bold text-gray-900 mb-2">السعر (ج.م) *</label>
          <input v-model="form.price" type="number" required placeholder="مثال: 15000" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
        </div>

        <div>
          <label class="block text-sm font-bold text-gray-900 mb-2">الحالة *</label>
          <select v-model="form.condition" required class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none">
            <option value="جديد">جديد</option>
            <option value="مستعمل">مستعمل</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-bold text-gray-900 mb-2">الموقع (المحافظة / المدينة) *</label>
          <input v-model="form.location" type="text" required placeholder="مثال: الفيوم، وسط البلد" class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none" />
        </div>

        <div class="md:col-span-2">
          <label class="block text-sm font-bold text-gray-900 mb-2">الوصف التفصيلي *</label>
          <textarea v-model="form.description" rows="4" required placeholder="اكتب تفاصيل المنتج، حالته، مدة الاستخدام، والملحقات..." class="w-full bg-gray-50 border border-gray-200 rounded-lg py-2.5 px-4 focus:border-primary-500 outline-none resize-none"></textarea>
        </div>
      </div>

      <div v-if="submitError" class="p-3 bg-red-50 text-red-700 text-sm rounded-lg border border-red-100">
        {{ submitError }}
      </div>

      <div class="flex justify-end gap-3 pt-4 border-t border-gray-100">
        <BaseButton variant="outline" type="button" @click="$router.back()">إلغاء</BaseButton>
        <BaseButton type="submit" :disabled="loading">
          {{ loading ? 'جاري النشر...' : 'نشر الإعلان الآن' }}
        </BaseButton>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: ['auth'] })
useHead({ title: 'أضف إعلاناً جديداً' })

const categoryStore = useCategoriesStore()
const authStore = useAuthStore()
const { getApiBaseUrl } = useApi()
const router = useRouter()

const selectedFiles = ref<File[]>([])
const previewUrls = ref<string[]>([])
const imageError = ref('')
const submitError = ref('')
const loading = ref(false)

const form = reactive({
  title: '',
  categoryId: '',
  price: '',
  condition: 'مستعمل',
  location: '',
  description: ''
})

const handleFileUpload = (event: Event) => {
  imageError.value = ''
  const target = event.target as HTMLInputElement
  if (!target.files || target.files.length === 0) return

  const incomingFiles = Array.from(target.files)
  const availableSlots = 5 - selectedFiles.value.length

  if (availableSlots <= 0) {
    imageError.value = 'تم الوصول للحد الأقصى (5 صور).'
    return
  }

  const allowedTypes = ['image/jpeg', 'image/png', 'image/webp']
  for (const file of incomingFiles) {
    if (selectedFiles.value.length >= 5) break

    if (!allowedTypes.includes(file.type)) {
      imageError.value = `الملف ${file.name} غير مدعوم. الصيغ المدعومة: JPG, PNG, WEBP.`
      continue
    }

    if (file.size > 5 * 1024 * 1024) {
      imageError.value = `حجم الصورة ${file.name} أكبر من 5 ميجابايت.`
      continue
    }

    selectedFiles.value.push(file)
    previewUrls.value.push(URL.createObjectURL(file))
  }

  target.value = ''
}

const removeSelectedImage = (index: number) => {
  if (previewUrls.value[index]) {
    URL.revokeObjectURL(previewUrls.value[index])
  }
  selectedFiles.value.splice(index, 1)
  previewUrls.value.splice(index, 1)
}

const submitListing = async () => {
  submitError.value = ''

  if (selectedFiles.value.length === 0) {
    imageError.value = 'يرجى اختيار صورة واحدة على الأقل للمنتج.'
    return
  }

  loading.value = true
  try {
    const apiBase = getApiBaseUrl()
    const formData = new FormData()
    formData.append('title', form.title)
    formData.append('category_id', form.categoryId)
    formData.append('price', form.price)
    formData.append('condition', form.condition)
    formData.append('location', form.location)
    formData.append('description', form.description)

    selectedFiles.value.forEach(file => {
      formData.append('images', file)
    })

    const res = await $fetch<{ success: boolean; data: { slug?: string; id?: number }; message?: string }>(`${apiBase}/listings/`, {
      method: 'POST',
      body: formData,
      headers: {
        Authorization: `Bearer ${authStore.token}`
      }
    })

    if (res.success) {
      alert('تم نشر الإعلان بنجاح!')
      const slugOrId = res.data?.slug || res.data?.id
      router.push(slugOrId ? `/listing/${slugOrId}` : '/dashboard')
    } else {
      submitError.value = res.message || 'حدث خطأ أثناء نشر الإعلان.'
    }
  } catch (err: any) {
    submitError.value = err?.data?.message || 'فشل إرسال الإعلان، تحقق من البيانات والاتصال.'
  } finally {
    loading.value = false
  }
}

onUnmounted(() => {
  previewUrls.value.forEach(url => URL.revokeObjectURL(url))
})
</script>
