import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/api'

export const useKnowledgeBaseStore = defineStore('knowledgeBase', () => {
  const knowledgeBases = ref<any[]>([])

  async function fetchAll() {
    const res = await api.get('/knowledge-bases/')
    knowledgeBases.value = res.data
  }

  async function create(data: any) {
    await api.post('/knowledge-bases/', data)
    await fetchAll()
  }

  async function remove(id: number) {
    await api.delete(`/knowledge-bases/${id}`)
    await fetchAll()
  }

  return { knowledgeBases, fetchAll, create, remove }
})
