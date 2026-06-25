import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/api'

export const useKnowledgeBaseStore = defineStore('knowledgeBase', () => {
  const knowledgeBases = ref<any[]>([])
  const currentKB = ref<any>(null)

  async function fetchAll() {
    const res = await api.get('/knowledge-bases/')
    knowledgeBases.value = res.data.data.items || []
  }

  async function create(data: { name: string; description?: string; embedding_model?: string; is_public?: boolean }) {
    await api.post('/knowledge-bases/', data)
    await fetchAll()
  }

  async function update(id: number, data: any) {
    await api.put(`/knowledge-bases/${id}`, data)
    await fetchAll()
  }

  async function remove(id: number) {
    await api.delete(`/knowledge-bases/${id}`)
    await fetchAll()
  }

  async function fetchDetail(id: number) {
    const res = await api.get(`/knowledge-bases/${id}`)
    currentKB.value = res.data.data
    return currentKB.value
  }

  async function addDocuments(kbId: number, documentIds: number[]) {
    const res = await api.post(`/knowledge-bases/${kbId}/documents`, { document_ids: documentIds })
    await fetchDetail(kbId)
    return res.data.data
  }

  async function removeDocument(kbId: number, documentId: number) {
    await api.delete(`/knowledge-bases/${kbId}/documents/${documentId}`)
    await fetchDetail(kbId)
  }

  return { knowledgeBases, currentKB, fetchAll, create, update, remove, fetchDetail, addDocuments, removeDocument }
})
