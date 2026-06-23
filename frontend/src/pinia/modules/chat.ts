import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/api'

export const useChatStore = defineStore('chat', () => {
  const conversations = ref<any[]>([])
  const currentMessages = ref<any[]>([])
  const isStreaming = ref(false)

  async function loadConversations() {
    const res = await api.get('/chat/')
    conversations.value = res.data
  }

  async function loadMessages(convId: number) {
    const res = await api.get(`/chat/${convId}/messages`)
    currentMessages.value = res.data
  }

  async function sendMessage(convId: number, content: string) {
    // SSE 流式接收
    const response = await fetch(`/api/v1/chat/${convId}/messages`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content }),
    })
    // TODO: SSE stream handling
    return response
  }

  return { conversations, currentMessages, isStreaming, loadConversations, loadMessages, sendMessage }
})
