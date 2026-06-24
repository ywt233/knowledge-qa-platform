import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '@/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref<any>(null)
  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')

  async function login(username: string, password: string) {
    const res = await api.post('/auth/login', { username, password })
    token.value = res.data.data.access_token
    user.value = res.data.data.user
    localStorage.setItem('token', token.value)
  }

  async function fetchUser() {
    try { const res = await api.get('/auth/me'); user.value = res.data.data }
    catch { logout() }
  }

  function logout() {
    token.value = ''; user.value = null
    localStorage.removeItem('token')
  }

  return { token, user, isLoggedIn, isAdmin, login, fetchUser, logout }
})
