import axios from 'axios'
import { useUserStore } from '../stores/user'
import router from '../router'

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    const userStore = useUserStore()
    
    if (error.response?.status === 401) {
      // 只有在已经有token的情况下才认为是token过期，需要跳转
      // 如果没有token，说明是登录失败，应该让页面自己处理
      if (userStore.token) {
        // Token过期或无效，清除用户信息并跳转到认证页面
        userStore.logout()
        router.push('/auth')
      }
      // 如果没有token，不进行跳转，让当前页面处理错误
    }
    
    // 统一错误处理
    const message = error.response?.data?.message || error.message || '请求失败'
    console.error('API Error:', message)
    
    return Promise.reject({
      message,
      status: error.response?.status,
      data: error.response?.data
    })
  }
)

export default api