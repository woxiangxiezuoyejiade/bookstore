<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 flex items-center justify-center" style="padding: 1rem;">
    <!-- Toast 组件 -->
    <Toast />
    
    <!-- 背景装饰 -->
    <div class="absolute inset-0 overflow-hidden">
      <div class="absolute -top-40 -right-40 w-80 h-80 bg-purple-300 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob"></div>
      <div class="absolute -bottom-40 -left-40 w-80 h-80 bg-yellow-300 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob animation-delay-2000"></div>
      <div class="absolute top-40 left-40 w-80 h-80 bg-pink-300 rounded-full mix-blend-multiply filter blur-xl opacity-70 animate-blob animation-delay-4000"></div>
    </div>
    
    <!-- 主要内容 -->
    <div class="relative z-10 w-full" style="max-width: 28rem;">
      <!-- Logo 和标题区域 -->
      <div class="text-center" style="margin-bottom: 1rem;">
        <div class="inline-flex items-center justify-center w-16 h-16 bg-primary rounded-full shadow-lg" style="margin-bottom: 0.5rem;">
            <img src="../../public/bookicon.svg" alt="logo" class="w-full h-full"/>
        </div>
        <h1 class="text-3xl font-bold text-gray-900" style="margin-bottom: 1rem;">书香阁</h1>
        <p class="text-gray-600 text-lg">{{ isLogin ? '欢迎回来，请登录您的账户' : '创建新账户，开始您的阅读之旅' }}</p>
      </div>

      <!-- 认证卡片 -->
      <div class="bg-white/90 backdrop-blur-sm rounded-2xl shadow-xl border border-white/20 overflow-hidden">
        <!-- 登录表单 -->
        <div v-if="isLogin" style="padding: 1.5rem;">
          <h2 class="text-2xl font-bold text-center text-gray-900" style="margin-bottom: 2rem;">登录账户</h2>
          
          <form @submit.prevent="handleLogin">
            <div style="margin-bottom: 2rem;">
              <div style="margin-bottom: 1.5rem;">
                <label class="block text-sm font-medium text-gray-700" style="margin-bottom: 0.5rem;">用户名</label>
                <IconField iconPosition="left">
                  <InputIcon class="pi pi-user text-gray-400"></InputIcon>
                  <InputText 
                    v-model="loginForm.username" 
                    type="text" 
                    placeholder="请输入用户名"
                    required 
                    class="w-full border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent transition-all duration-200"
                    style="height: 2.5rem; padding-left: 2.5rem; padding-right: 1rem;"
                    :class="{ 'border-red-300 bg-red-50': fieldErrors.username }"
                  />
                </IconField>
                <div v-if="fieldErrors.username" class="text-red-600 text-xs mt-1">{{ fieldErrors.username }}</div>
              </div>

              <div style="margin-bottom: 1.5rem;">
                <label class="block text-sm font-medium text-gray-700" style="margin-bottom: 0.5rem;">密码</label>
                <IconField iconPosition="left">
                  <InputIcon class="pi pi-lock text-gray-400"></InputIcon>
                  <InputText 
                    v-model="loginForm.password" 
                    type="password" 
                    placeholder="请输入密码"
                    required 
                    class="w-full border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent transition-all duration-200"
                    style="height: 2.5rem; padding-left: 2.5rem; padding-right: 1rem;"
                    :class="{ 'border-red-300 bg-red-50': fieldErrors.password }"
                  />
                </IconField>
                <div v-if="fieldErrors.password" class="text-red-600 text-xs mt-1">{{ fieldErrors.password }}</div>
              </div>
            </div>

            <button 
              type="submit" 
              :disabled="loading"
              class="w-full bg-primary hover:bg-primary-dark text-white font-semibold rounded-lg transition-all duration-200 transform hover:scale-[1.02] disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none flex items-center justify-center"
              style="height: 2.5rem; margin-bottom: 2rem;"
            >
              <ProgressSpinner v-if="loading" style="width: 20px; height: 20px" strokeWidth="4" class="mr-2" />
              <span>{{ loading ? '登录中...' : '登录' }}</span>
            </button>
          </form>
          
          <div class="text-center">
            <div class="relative" style="margin-bottom: 1.5rem;">
              <div class="absolute inset-0 flex items-center">
                <div class="w-full border-t border-gray-300"></div>
              </div>
              <div class="relative flex justify-center text-sm">
                <span class="bg-white text-gray-500" style="padding: 0 0.5rem;">还没有账户？</span>
              </div>
            </div>
            
            <button 
              @click="toggleAuthMode" 
              class="w-full border border-gray-300 text-gray-700 font-semibold rounded-lg hover:bg-gray-50 transition-all duration-200 transform hover:scale-[1.02]"
              style="height: 2.5rem;"
            >
              立即注册
            </button>
          </div>
        </div>
        
        <!-- 注册表单 -->
        <div v-else style="padding: 2rem;">
          <h2 class="text-2xl font-bold text-center text-gray-900" style="margin-bottom: 2rem;">创建账户</h2>
          
          <form @submit.prevent="handleRegister">
            <div style="margin-bottom: 2rem;">
              <div style="margin-bottom: 1.5rem;">
                <label class="block text-sm font-medium text-gray-700" style="margin-bottom: 0.5rem;">用户名</label>
                <IconField iconPosition="left">
                  <InputIcon class="pi pi-user text-gray-400"></InputIcon>
                  <InputText 
                    v-model="registerForm.username" 
                    type="text" 
                    placeholder="创建您的用户名"
                    required 
                    class="w-full border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent transition-all duration-200"
                    style="height: 2.5rem; padding-left: 2.5rem; padding-right: 1rem;"
                    :class="{ 'border-red-300 bg-red-50': fieldErrors.username }"
                  />
                </IconField>
                <div v-if="fieldErrors.username" class="text-red-600 text-xs mt-1">{{ fieldErrors.username }}</div>
              </div>
              
              <div style="margin-bottom: 1.5rem;">
                <label class="block text-sm font-medium text-gray-700" style="margin-bottom: 0.5rem;">邮箱</label>
                <IconField iconPosition="left">
                  <InputIcon class="pi pi-at text-gray-400"></InputIcon>
                  <InputText 
                    v-model="registerForm.email" 
                    type="email" 
                    placeholder="请输入您的邮箱"
                    required 
                    class="w-full border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent transition-all duration-200"
                    style="height: 2.5rem; padding-left: 2.5rem; padding-right: 1rem;"
                    :class="{ 'border-red-300 bg-red-50': fieldErrors.email }"
                  />
                </IconField>
                <div v-if="fieldErrors.email" class="text-red-600 text-xs mt-1">{{ fieldErrors.email }}</div>
              </div>

              <div style="margin-bottom: 1.5rem;">
                <label class="block text-sm font-medium text-gray-700" style="margin-bottom: 0.5rem;">密码</label>
                <IconField iconPosition="left">
                  <InputIcon class="pi pi-lock text-gray-400"></InputIcon>
                  <InputText 
                    v-model="registerForm.password" 
                    type="password" 
                    placeholder="设置您的密码（至少6位）"
                    required 
                    class="w-full border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent transition-all duration-200"
                    style="height: 2.5rem; padding-left: 2.5rem; padding-right: 1rem;"
                    :class="{ 'border-red-300 bg-red-50': fieldErrors.password }"
                  />
                </IconField>
                <div v-if="fieldErrors.password" class="text-red-600 text-xs mt-1">{{ fieldErrors.password }}</div>
              </div>
            </div>

            <button 
              type="submit" 
              :disabled="loading"
              class="w-full bg-primary hover:bg-primary-dark text-white font-semibold rounded-lg transition-all duration-200 transform hover:scale-[1.02] disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none flex items-center justify-center"
              style="height: 2.5rem; margin-bottom: 2rem;"
            >
              <ProgressSpinner v-if="loading" style="width: 20px; height: 20px" strokeWidth="4" class="mr-2" />
              <span>{{ loading ? '注册中...' : '创建账户' }}</span>
            </button>
          </form>
          
          <div class="text-center">
            <div class="relative" style="margin-bottom: 1.5rem;">
              <div class="absolute inset-0 flex items-center">
                <div class="w-full border-t border-gray-300"></div>
              </div>
              <div class="relative flex justify-center text-sm">
                <span class="bg-white text-gray-500" style="padding: 0 0.5rem;">已有账户？</span>
              </div>
            </div>
            
            <button 
              @click="toggleAuthMode" 
              class="w-full border border-gray-300 text-gray-700 font-semibold rounded-lg hover:bg-gray-50 transition-all duration-200 transform hover:scale-[1.02]"
              style="height: 2.5rem;"
            >
              返回登录
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useToast } from "primevue/usetoast";

// 导入 PrimeVue 组件
import Toast from 'primevue/toast'
import InputText from 'primevue/inputtext'
import IconField from 'primevue/iconfield'
import InputIcon from 'primevue/inputicon'
import ProgressSpinner from 'primevue/progressspinner'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const toast = useToast()

// 状态变量
const isLogin = ref(true)
const loading = ref(false)
const fieldErrors = ref({})

// 表单数据
const loginForm = ref({
  username: '',
  password: ''
})

const registerForm = ref({
  username: '',
  email: '',
  password: ''
})

// Toast 消息方法
const showSuccess = (summary, detail) => {
  toast.add({ 
    severity: 'success', 
    summary, 
    detail, 
    life: 3000 
  })
}

const showError = (summary, detail) => {
  toast.add({ 
    severity: 'error', 
    summary, 
    detail, 
    life: 5000 
  })
}

const showWarn = (summary, detail) => {
  toast.add({ 
    severity: 'warn', 
    summary, 
    detail, 
    life: 4000 
  })
}

const showInfo = (summary, detail) => {
  toast.add({ 
    severity: 'info', 
    summary, 
    detail, 
    life: 3000 
  })
}

// 清除所有错误信息
const clearErrors = () => {
  fieldErrors.value = {}
}

// 表单验证
const validateLoginForm = () => {
  const errors = {}
  
  if (!loginForm.value.username.trim()) {
    errors.username = '请输入用户名'
  }
  
  if (!loginForm.value.password.trim()) {
    errors.password = '请输入密码'
  }
  
  return errors
}

const validateRegisterForm = () => {
  const errors = {}
  
  if (!registerForm.value.username.trim()) {
    errors.username = '请输入用户名'
  } else if (registerForm.value.username.length < 3) {
    errors.username = '用户名至少需要3个字符'
  }
  
  if (!registerForm.value.email.trim()) {
    errors.email = '请输入邮箱'
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(registerForm.value.email)) {
    errors.email = '请输入有效的邮箱地址'
  }
  
  if (!registerForm.value.password.trim()) {
    errors.password = '请输入密码'
  } else if (registerForm.value.password.length < 6) {
    errors.password = '密码至少需要6个字符'
  }
  
  return errors
}

// 提取错误信息的辅助函数
const extractErrorMessage = (err) => {
  console.log('错误对象:', err)
  
  // 如果是字符串，直接返回
  if (typeof err === 'string') {
    return err
  }
  
  // 如果有response.data.message
  if (err.response?.data?.message) {
    return err.response.data.message
  }
  
  // 如果有response.data.error
  if (err.response?.data?.error) {
    return err.response.data.error
  }
  
  // 如果有message属性
  if (err.message) {
    return err.message
  }
  
  // 如果是网络错误
  if (err.code === 'NETWORK_ERROR' || err.code === 'ERR_NETWORK') {
    return '网络连接失败，请检查网络设置'
  }
  
  // 根据状态码返回默认消息
  if (err.response?.status) {
    switch (err.response.status) {
      case 400:
        return '请求参数错误'
      case 401:
        return '用户名或密码错误'
      case 403:
        return '访问被拒绝'
      case 404:
        return '服务不存在'
      case 500:
        return '服务器内部错误'
      default:
        return `请求失败 (${err.response.status})`
    }
  }
  
  return '操作失败，请稍后再试'
}

// 切换登录/注册模式
const toggleAuthMode = () => {
  isLogin.value = !isLogin.value
  clearErrors()
  // 清空表单
  loginForm.value = { username: '', password: '' }
  registerForm.value = { username: '', email: '', password: '' }
}

// 处理登录
const handleLogin = async () => {
  if (loading.value) return
  
  clearErrors()
  
  // 前端验证
  const validationErrors = validateLoginForm()
  if (Object.keys(validationErrors).length > 0) {
    fieldErrors.value = validationErrors
    showWarn('表单验证失败', '请填写所有必填字段')
    return
  }
  
  loading.value = true
  
  try {
    const result = await userStore.login(loginForm.value.username, loginForm.value.password)
    
    // 显示成功弹窗
    showSuccess('登录成功', `欢迎回来，${result.user.username}！`)
    
    // 根据用户类型跳转到不同页面
    setTimeout(() => {
      if (result.user.admin) {
        // 管理员跳转到admin页面
        router.push('/admin')
        showInfo('管理员登录', '正在跳转到管理后台...')
      } else {
        // 普通用户跳转到主页
        const redirectPath = route.query.redirect || '/'
        router.push(redirectPath)
        showInfo('用户登录', '正在跳转到主页...')
      }
    }, 1500)
    
  } catch (err) {
    console.error('登录错误:', err)
    const errorMessage = extractErrorMessage(err)
    // 使用弹窗显示错误信息，而不是控制台
    showError('登录失败', errorMessage)
  } finally {
    loading.value = false
  }
}

// 处理注册
const handleRegister = async () => {
  if (loading.value) return
  
  clearErrors()
  
  // 前端验证
  const validationErrors = validateRegisterForm()
  if (Object.keys(validationErrors).length > 0) {
    fieldErrors.value = validationErrors
    showWarn('表单验证失败', '请填写所有必填字段并确保格式正确')
    return
  }
  
  loading.value = true
  
  try {
    await userStore.register(
      registerForm.value.username,
      registerForm.value.email,
      registerForm.value.password
    )
    
    showSuccess('注册成功', '账户创建成功！正在自动登录...')
    
    // 注册成功后自动登录
    const loginResult = await userStore.login(registerForm.value.username, registerForm.value.password)
    
    showInfo('自动登录成功', '正在跳转...')
    
    // 延迟跳转，根据用户类型决定跳转页面
    setTimeout(() => {
      if (loginResult.user.admin) {
        router.push('/admin')
        showInfo('管理员注册', '正在跳转到管理后台...')
      } else {
        const redirectPath = route.query.redirect || '/'
        router.push(redirectPath)
        showInfo('用户注册', '正在跳转到主页...')
      }
    }, 2000)
    
  } catch (err) {
    console.error('注册错误:', err)
    const errorMessage = extractErrorMessage(err)
    // 使用弹窗显示错误信息
    showError('注册失败', errorMessage)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
@keyframes blob {
  0% {
    transform: translate(0px, 0px) scale(1);
  }
  33% {
    transform: translate(30px, -50px) scale(1.1);
  }
  66% {
    transform: translate(-20px, 20px) scale(0.9);
  }
  100% {
    transform: translate(0px, 0px) scale(1);
  }
}

.animate-blob {
  animation: blob 7s infinite;
}

.animation-delay-2000 {
  animation-delay: 2s;
}

.animation-delay-4000 {
  animation-delay: 4s;
}

/* 自定义输入框样式 */
:deep(.p-inputtext) {
  border-radius: 0.5rem;
  border: 1px solid #d1d5db;
  transition: all 0.2s;
}

:deep(.p-inputtext:focus) {
  border-color: transparent;
  box-shadow: 0 0 0 2px rgb(59 130 246 / 0.5);
}

/* 自定义进度条颜色 */
:deep(.p-progress-spinner-circle) {
  stroke: currentColor;
}
</style>