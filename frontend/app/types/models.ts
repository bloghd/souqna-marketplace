export interface Category {
  id: number
  name: string
  slug: string
  icon: string
}

export interface Listing {
  id: number
  title: string
  slug: string
  price: number
  currency: string
  location: string
  createdAt: string
  image: string
  isPromoted?: boolean
  condition?: 'جديد' | 'مستعمل'
}
