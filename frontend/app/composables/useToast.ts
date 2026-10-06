export interface ToastItem {
  id: string
  title?: string
  message: string
  type: 'success' | 'info' | 'warning' | 'error'
  duration?: number
  actionUrl?: string
}

const toasts = ref<ToastItem[]>([])

export function useToast() {
  function playChimeSound() {
    if (typeof window === 'undefined') return
    try {
      const AudioContextClass = window.AudioContext || (window as any).webkitAudioContext
      if (!AudioContextClass) return
      const ctx = new AudioContextClass()

      // نغمة أولى هادئة
      const osc1 = ctx.createOscillator()
      const gain1 = ctx.createGain()
      osc1.type = 'sine'
      osc1.frequency.setValueAtTime(587.33, ctx.currentTime) // D5
      gain1.gain.setValueAtTime(0.08, ctx.currentTime)
      gain1.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.35)
      osc1.connect(gain1)
      gain1.connect(ctx.destination)
      osc1.start(ctx.currentTime)
      osc1.stop(ctx.currentTime + 0.35)

      // نغمة ثانية أعلى تأكيداً
      const osc2 = ctx.createOscillator()
      const gain2 = ctx.createGain()
      osc2.type = 'sine'
      osc2.frequency.setValueAtTime(880.0, ctx.currentTime + 0.1) // A5
      gain2.gain.setValueAtTime(0.08, ctx.currentTime + 0.1)
      gain2.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.5)
      osc2.connect(gain2)
      gain2.connect(ctx.destination)
      osc2.start(ctx.currentTime + 0.1)
      osc2.stop(ctx.currentTime + 0.5)
    } catch {
      // تجاهل إذا كانت بيئة المتصفح تحظر الصوت قبل التفاعل
    }
  }

  function show(toast: Omit<ToastItem, 'id'> & { playSound?: boolean }) {
    const id = Math.random().toString(36).substring(2, 9)
    const newToast: ToastItem = {
      id,
      duration: 4000,
      ...toast
    }

    toasts.value.push(newToast)

    if (toast.playSound) {
      playChimeSound()
    }

    if (newToast.duration && newToast.duration > 0) {
      setTimeout(() => {
        dismiss(id)
      }, newToast.duration)
    }

    return id
  }

  function dismiss(id: string) {
    toasts.value = toasts.value.filter(t => t.id !== id)
  }

  function success(message: string, title?: string) {
    return show({ type: 'success', message, title })
  }

  function info(message: string, title?: string, options?: { actionUrl?: string; playSound?: boolean }) {
    return show({ type: 'info', message, title, ...options })
  }

  function warning(message: string, title?: string) {
    return show({ type: 'warning', message, title })
  }

  function error(message: string, title?: string) {
    return show({ type: 'error', message, title })
  }

  return {
    toasts,
    show,
    dismiss,
    success,
    info,
    warning,
    error,
    playChimeSound
  }
}
