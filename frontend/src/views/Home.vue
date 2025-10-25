<script setup>
import { onMounted } from 'vue'
import { useUserStore } from '../stores/user'
import { useCartStore } from '../stores/cart'
import Header from '../components/Header.vue'
import Footer from '../components/Footer.vue'

const userStore = useUserStore()
const cartStore = useCartStore()

// 初始化
onMounted(async () => {
  // 初始化用户认证状态
  await userStore.initializeAuth()
  
  // 如果用户已登录，初始化购物车
  if (userStore.isAuthenticated) {
    await cartStore.initializeCart()
  }
})
</script>

<template>
  <div class="min-h-screen flex flex-col bg-base-200">
    <!-- 头部导航 -->
    <Header class="fixed top-0 left-0 right-0 z-50" />
    <!-- 主内容区域 -->
    <main class="flex-1 w-full" style="padding-top: 80px; padding-left: 50px; padding-right: 50px;">
      <!-- 路由视图 -->
      <router-view />
    </main>
    
    <!-- 页脚 -->
    <Footer />
    
    <!-- 确认对话框 -->
    <ConfirmDialog />
  </div>
</template>

