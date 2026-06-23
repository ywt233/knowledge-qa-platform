import { createPinia } from 'pinia'

const pinia = createPinia()

export default pinia

// 导出所有 stores
export { useAuthStore } from './modules/auth'
export { useChatStore } from './modules/chat'
export { useDocumentStore } from './modules/document'
export { useKnowledgeBaseStore } from './modules/knowledgeBase'
