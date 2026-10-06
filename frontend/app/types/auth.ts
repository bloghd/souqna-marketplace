export interface User {
  id: number
  name: string
  email: string
  avatar?: string
  role: string
}

export interface AuthResponse {
  success: boolean
  data: {
    token?: string
    user: User
  }
  message?: string
}
