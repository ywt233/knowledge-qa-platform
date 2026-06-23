import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 60000,
})

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error),
)

// 响应拦截器
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const { status, data } = error.response || {}
    let message = '请求失败'

    switch (status) {
      case 401:
        message = '登录已过期，请重新登录'
        localStorage.removeItem('token')
        window.location.href = '/login'
        break
      case 403:
        message = '没有权限执行此操作'
        break
      case 404:
        message = '请求的资源不存在'
        break
      case 500:
        message = data?.message || '服务器内部错误'
        break
    }

    ElMessage.error(message)
    return Promise.reject(error)
  },
)

export { api }
