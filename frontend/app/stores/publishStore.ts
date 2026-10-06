import { defineStore } from 'pinia'

export const usePublishStore = defineStore('publish', () => {
  const step = ref(1)
  const isSubmitting = ref(false)
  
  // هيكل مسودة الإعلان
  const draft = reactive({
    categoryId: null as number | null,
    title: '',
    description: '',
    price: '',
    condition: 'مستعمل',
    images: [] as { file: File; url: string }[],
    location: 'القاهرة'
  })

  const nextStep = () => { if (step.value < 4) step.value++ }
  const prevStep = () => { if (step.value > 1) step.value-- }
  
  const resetDraft = () => {
    step.value = 1
    draft.categoryId = null
    draft.title = ''
    draft.description = ''
    draft.price = ''
    draft.condition = 'مستعمل'
    draft.images = []
  }

  return { step, draft, isSubmitting, nextStep, prevStep, resetDraft }
})
