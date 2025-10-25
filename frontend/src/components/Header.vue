<template>
  <div class="w-full card">
    <Menubar :model="menuItems">
      <!-- Logo和网站名称 -->
      <template #start>
        <div class="flex items-center cursor-pointer" @click="goToHome">
          <div class="w-10">
            <img src="../../public/bookicon.svg" alt="logo" class="w-full h-full">
          </div>
          <span class="ml-2 text-xl font-bold text-primary">书香阁</span>
        </div>
      </template>

      <!-- 菜单项 -->
      <template #item="{ item, props, hasSubmenu, root }">
        <a v-ripple class="flex items-center" v-bind="props.action" :class="{ 'bg-primary-50 text-primary-600': item.isActive }">
          <i v-if="item.icon" :class="item.icon" class="mr-2"></i>
          <span>{{ item.label }}</span>
          <Badge v-if="item.badge" :class="{ 'ml-auto': !root, 'ml-2': root }" :value="item.badge" />
          <span v-if="item.shortcut" class="ml-auto border border-surface rounded bg-emphasis text-muted-color text-xs p-1">{{ item.shortcut }}</span>
          <i v-if="hasSubmenu" :class="['pi pi-angle-down ml-auto', { 'pi-angle-down': root, 'pi-angle-right': !root }]"></i>
        </a>
      </template>

      <!-- 右侧区域 -->
      <template #end>
        <div class="flex items-center gap-4">
          <!-- 图书分类选择器 -->
          <div class="flex items-center gap-2">
            <label class="text-sm font-medium">分类:</label>
            <Select 
              v-model="selectedCategory" 
              :options="categories" 
              optionLabel="label" 
              optionValue="value"
              placeholder="选择分类" 
              class="w-36"
              @change="handleCategoryChange"
            />
          </div>

          <!-- 搜索框 -->
          <div class="flex items-center">
            <InputText 
              v-model="searchQuery"
              placeholder="搜索图书、作者..." 
              type="text" 
              class="w-56"
              @keyup.enter="handleSearch"
            />
          </div>

          <!-- 用户菜单或登录按钮 -->
          <div v-if="isAuthenticated" class="flex items-center gap-2">
            <Avatar 
              :label="username.charAt(0).toUpperCase()" 
              shape="circle" 
              class="bg-primary text-primary-contrast"
            />
            <Menu ref="userMenu" :model="userMenuItems" :popup="true" />
            <Button 
              :label="username" 
              icon="pi pi-angle-down" 
              text 
              @click="toggleUserMenu"
            />
          </div>
          <div v-else>
            <Button 
              label="登录/注册" 
              icon="pi pi-user" 
              @click="handleLogin"
            />
          </div>
        </div>
      </template>
    </Menubar>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useCartStore } from '../stores/cart'
import emitter from '../utils/mitt'
import { useConfirm } from 'primevue/useconfirm'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const cartStore = useCartStore()

// 响应式数据
const searchQuery = ref('')
const selectedCategory = ref('')
const userMenu = ref()

// 图书分类选项
const categories = ref([
  { value: '', label: '全部分类' },
  { value: 'FICTION', label: '小说' },
  { value: 'SCIENCE_FICTION', label: '科幻' },
  { value: 'FANTASY', label: '奇幻' },
  { value: 'MYSTERY', label: '悬疑' },
  { value: 'BIOGRAPHY', label: '传记' },
  { value: 'HISTORY', label: '历史' },
  { value: 'TECHNOLOGY', label: '科技' },
  { value: 'PHILOSOPHY', label: '哲学' }
])

// 主菜单项
const menuItems = computed(() => [
  {
    label: '首页',
    icon: 'pi pi-home',
    command: () => goToHome(),
    isActive: route.name === 'home'
  },
  {
    label: '订单',
    icon: 'pi pi-shopping-bag',
    command: () => goToOrders(),
    isActive: route.name === 'orders'
  },
  {
    label: '浏览历史',
    icon: 'pi pi-history',
    command: () => goToHistory(),
    isActive: route.name === 'viewing-history'
  },
  {
    label: '购物车',
    icon: 'pi pi-shopping-cart',
    command: () => goToCart(),
    isActive: route.name === 'cart'
  },
  {
    label: '促销',
    icon: 'pi pi-tag',
    badge: '热门',
    items: [
      {
        label: '限时折扣',
        icon: 'pi pi-clock',
        command: () => goToPromotion('discount')
      },
      {
        label: '特价图书',
        icon: 'pi pi-dollar',
        command: () => goToPromotion('special_price')
      }
    ]
  }
])

// 用户菜单项
const userMenuItems = ref([
  {
    label: '地址管理',
    icon: 'pi pi-map-marker',
    command: () => handleAddress()
  },
  {
    label: '售后详情',
    icon: 'pi pi-info-circle',
    command: () => handleAfterSale()
  },
  {
    label: '退出登录',
    icon: 'pi pi-sign-out',
    command: () => handleLogout()
  }
])


// 计算属性
const isAuthenticated = computed(() => userStore.isAuthenticated)
const username = computed(() => userStore.username)
const cartItemCount = computed(() => cartStore.totalItems)

const confirm = useConfirm()

// 检查认证状态的辅助函数
const checkAuthAndProceed = (action, actionName = '此操作') => {
  if (!isAuthenticated.value) {
    confirm.require({
      message: `${actionName}需要登录，是否前往登录页面？`,
      header: '需要登录',
      icon: 'pi pi-exclamation-triangle',
      acceptLabel: '去登录',
      rejectLabel: '取消',
      accept: () => {
        router.push({ name: 'auth' })
      }
    })
    return false
  }
  action()
  return true
}

// 方法
const handleSearch = () => {
  if (searchQuery.value.trim()) {
    checkAuthAndProceed(() => {
      emitter.emit('search', searchQuery.value.trim())
      router.push({ name: 'books', query: { search: searchQuery.value.trim() } })
    }, '搜索功能')
  }
}

const handleCategoryChange = () => {
  checkAuthAndProceed(() => {
    emitter.emit('categoryFilter', selectedCategory.value)
    if (selectedCategory.value) {
      router.push({ name: 'books', query: { category: selectedCategory.value } })
    } else {
      router.push({ name: 'books' })
    }
  }, '分类筛选')
}

const handleLogin = () => {
  router.push({ name: 'auth' })
}

const handleLogout = () => {
  userStore.logout()
  cartStore.items = []
  router.push({ name: 'books' })
}
const handleAddress = () => {
  router.push({ name: 'address' })
}

const handleAfterSale = () => {
  router.push({ name: 'after-sale' })
}
const goToCart = () => {
  checkAuthAndProceed(() => {
    router.push({ name: 'cart' })
  }, '查看购物车')
}

const goToOrders = () => {
  checkAuthAndProceed(() => {
    router.push({ name: 'orders' })
  }, '查看订单')
}

const goToHistory = () => {
  checkAuthAndProceed(() => {
    router.push({ name: 'viewing-history' })
  }, '查看浏览历史')
}

const goToPromotion = (promotion) => {
  checkAuthAndProceed(() => {
    router.push({ name: 'books', query: { promotion } })
  }, '查看促销')
}

const goToHome = () => {
  // 清除搜索条件
  searchQuery.value = ''
  selectedCategory.value = ''
  
  // 发送清除所有筛选条件的事件
  emitter.emit('clearAllFilters')
  
  // 跳转到首页
  router.push({ name: 'books' })
}

const toggleUserMenu = (event) => {
  userMenu.value.toggle(event)
}
</script>

<style scoped>

</style>