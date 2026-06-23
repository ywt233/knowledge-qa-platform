import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/api'

export const useDocumentStore = defineStore('document', () => {
  const documents = ref<any[]>([])
  const loading = ref(false)

  async function fetchDocuments(params?: any) {
    loading.value = true
    try {
      const res = await api.get('/documents/', { params })
      documents.value = res.data
    } finally {
      loading.value = false
    }
  }

  async function uploadDocument(file: File) {
    const formData = new FormData()
    formData.append('file', file)
    await api.post('/documents/upload', formData)
    await fetchDocuments()
  }

  async function deleteDocument(id: number) {
    await api.delete(`/documents/${id}`)
    await fetchDocuments()
  }

  return { documents, loading, fetchDocuments, uploadDocument, deleteDocument }
})
