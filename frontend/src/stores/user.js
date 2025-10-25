import { defineStore } from 'pinia'
import api from '../utils/api'

export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,
    token: localStorage.getItem('token') || null,
    loading: false,
    error: null
  }),
  
  getters: {
    isAuthenticated: (state) => !!state.token && !!state.user,
    isAdmin: (state) => state.user?.admin || false,
    username: (state) => state.user?.username || '',
    userInfo: (state) => state.user
  },
  
  actions: {
    // 登录
    async login(username, password) {
      this.loading = true
      this.error = null
      
      try {
        const data = await api.post('/login', { username, password })
        
        this.user = data.user
        this.token = data.token
        
        // 保存 token 到本地存储
        localStorage.setItem('token', this.token)
        
        return data
      } catch (error) {
        console.error('登录失败:', error)
        this.error = error.message || '登录失败'
        throw error
      } finally {
        this.loading = false
      }
    },
    
    // 注册
    async register(username, email, password) {
      this.loading = true
      this.error = null
      
      try {
        const data = await api.post('/register', { username, email, password })
        return data
      } catch (error) {
        console.error('注册失败:', error)
        this.error = error.message || '注册失败'
        throw error
      } finally {
        this.loading = false
      }
    },
    
    // 登出
    async logout() {
      this.loading = true
      
      try {
        // 调用后端登出接口
        if (this.token) {
          await api.post('/logout')
        }
      } catch (error) {
        console.error('登出请求失败:', error)
        // 即使后端请求失败，也要清除本地状态
      } finally {
        // 清除本地状态
        this.user = null
        this.token = null
        this.error = null
        localStorage.removeItem('token')
        this.loading = false
      }
    },
    
    // 获取当前用户信息
    async fetchCurrentUser() {
      if (!this.token) return null
      
      this.loading = true
      this.error = null
      
      try {
        const data = await api.get('/user')
        this.user = data
        return data
      } catch (error) {
        console.error('获取用户信息失败:', error)
        this.error = error.message || '获取用户信息失败'
        
        // 如果是认证错误，清除用户信息
        if (error.status === 401) {
          this.clearAuth()
        }
        
        throw error
      } finally {
        this.loading = false
      }
    },
    
    // 清除认证信息（内部方法）
    clearAuth() {
      this.user = null
      this.token = null
      this.error = null
      localStorage.removeItem('token')
    },
    
    // 初始化用户状态
    async initializeAuth() {
      if (this.token && !this.user) {
        try {
          await this.fetchCurrentUser()
        } catch (error) {
          console.error('初始化用户状态失败:', error)
          // 如果初始化失败，清除无效的token
          this.clearAuth()
        }
      }
    },
    
    // 检查管理员权限
    requireAdmin() {
      if (!this.isAdmin) {
        throw new Error('需要管理员权限')
      }
    },
    
    // 检查登录状态
    requireAuth() {
      if (!this.isAuthenticated) {
        throw new Error('需要登录')
      }
    }
  }
})