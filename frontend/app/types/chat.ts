export interface ChatMessage {
  id: number
  text: string
  senderId: number
  createdAt: string
  isRead: boolean
}

export interface Conversation {
  id: number
  user: { id: number; name: string; avatar: string; isOnline: boolean }
  listing: { id: number; title: string; image: string; price: number; currency: string }
  lastMessage: string
  lastMessageTime: string
  unreadCount: number
}
