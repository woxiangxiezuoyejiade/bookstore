<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import BookCard from '../components/BookCard.vue'
import BookDetail from '../components/BookDetail.vue'
import api from '../utils/api'
import emitter from '../utils/mitt'
import { useConfirm } from 'primevue/useconfirm'

const route = useRoute()
const router = useRouter()

const userStore = useUserStore()

// 响应式数据
const books = ref([])
const loading = ref(false)
const error = ref(null)
const currentPage = ref(1)
const totalPages = ref(1)
const totalBooks = ref(0)
const pageSize = ref(10)

// 书籍详情弹窗
const selectedBook = ref(null)
const showBookDetail = ref(false)

// 筛选参数（从路由或mitt事件获取）
const searchQuery = ref('')
const selectedCategory = ref('')
const promotionType = ref('')
const sortBy = ref('create_time')
const sortOrder = ref('desc')

// 计算属性
const hasBooks = computed(() => books.value.length > 0)
const startIndex = computed(() => (currentPage.value - 1) * pageSize.value + 1)
const endIndex = computed(() => Math.min(currentPage.value * pageSize.value, totalBooks.value))

// 获取图书列表
const fetchBooks = async () => {
  loading.value = true
  error.value = null
  
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value,
      sort_by: sortBy.value,
      sort_order: sortOrder.value
    }
    
    if (searchQuery.value) {
      params.search = searchQuery.value
    }
    
    if (selectedCategory.value) {
      params.category = selectedCategory.value
    }
    
    if (promotionType.value) {
      params.promotion_type = promotionType.value
    }
    
    const response = await api.get('/books', { params })
    
    books.value = response.books || []
    totalPages.value = response.pagination?.pages || 1
    totalBooks.value = response.pagination?.total || 0
    
  } catch (err) {
    error.value = err.message || '获取图书列表失败'
    console.error('获取图书列表失败:', err)
  } finally {
    loading.value = false
  }
}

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

// 显示书籍详情 - 添加认证检查
const handleShowDetail = (bookData) => {
  checkAuthAndProceed(() => {
    // bookData 现在是 API 响应数据，需要提取实际的书籍信息
    selectedBook.value = bookData
    showBookDetail.value = true
  }, '查看书籍详情')
}

// 处理书籍更新事件
const handleBookUpdated = (updatedBook) => {
  // 在books数组中找到对应的书籍并更新
  const index = books.value.findIndex(book => book.id === updatedBook.id)
  if (index !== -1) {
    books.value[index] = { ...books.value[index], ...updatedBook }
  }
}

// 分页处理 - 添加认证检查
const handlePageChange = (page) => {
  checkAuthAndProceed(() => {
    currentPage.value = page
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }, '翻页操作')
}

// 计算属性
const isAuthenticated = computed(() => userStore.isAuthenticated)


// 清除所有筛选条件
const clearAllFilters = () => {
  searchQuery.value = ''
  selectedCategory.value = ''
  currentPage.value = 1
  router.push({ name: 'home' })
}



// 获取分类标签
const getCategoryLabel = (category) => {
  const categories = {
    'FICTION': '小说',
    'SCIENCE_FICTION': '科幻',
    'FANTASY': '奇幻',
    'MYSTERY': '悬疑',
    'BIOGRAPHY': '传记',
    'HISTORY': '历史',
    'TECHNOLOGY': '科技',
    'PHILOSOPHY': '哲学'
  }
  return categories[category] || category
}

// 获取可见页码
const getVisiblePages = () => {
  const pages = []
  const total = totalPages.value
  const current = currentPage.value
  
  if (total <= 7) {
    for (let i = 1; i <= total; i++) {
      pages.push(i)
    }
  } else {
    pages.push(1)
    
    if (current > 4) {
      pages.push('...')
    }
    
    const start = Math.max(2, current - 1)
    const end = Math.min(total - 1, current + 1)
    
    for (let i = start; i <= end; i++) {
      if (i !== 1 && i !== total) {
        pages.push(i)
      }
    }
    
    if (current < total - 3) {
      pages.push('...')
    }
    
    if (total > 1) {
      pages.push(total)
    }
  }
  
  return pages
}

// 清除筛选条件
const clearFilters = () => {
  searchQuery.value = ''
  selectedCategory.value = ''
  currentPage.value = 1
  router.push('/')
}

// 监听路由查询参数变化
watch(() => route.query, (newQuery) => {
  searchQuery.value = newQuery.search || ''
  selectedCategory.value = newQuery.category || ''
  promotionType.value = newQuery.promotion || ''
  if (newQuery.sort_by) {
    sortBy.value = newQuery.sort_by
  }
  if (newQuery.sort_order) {
    sortOrder.value = newQuery.sort_order
  }
  currentPage.value = 1
}, { immediate: true })

// 监听数据变化，重新获取图书
watch([searchQuery, selectedCategory, promotionType, sortBy, sortOrder, currentPage], () => {
  fetchBooks()
})

// 监听mitt事件
onMounted(() => {
  emitter.on('search', (query) => {
    searchQuery.value = query || ''
    currentPage.value = 1
  })
  
  emitter.on('categoryFilter', (category) => {
    selectedCategory.value = category || ''
    currentPage.value = 1
  })
  
  // 监听清除所有筛选条件的事件
  emitter.on('clearAllFilters', () => {
    clearAllFilters()
  })
  
  fetchBooks()
})
</script>

<template>
  <div class="min-h-screen bg-gray-50 w-full">
    <div class="mx-auto px-10 sm:px-6 lg:px-8 py-8">
      <!-- 页面标题和统计信息 -->
      <div class="mb-8">
        <div class="flex justify-between items-center mb-6">
          <div>
            <h1 class="text-3xl font-bold mb-2">图书列表</h1>
            <p v-if="searchQuery || selectedCategory" class="text-gray-600">
              <span v-if="searchQuery">搜索: "{{ searchQuery }}"</span>
              <span v-if="searchQuery && selectedCategory"> | </span>
              <span v-if="selectedCategory">分类: {{ getCategoryLabel(selectedCategory) }}</span>
            </p>
          </div>
          
          <!-- 结果统计 -->
          <div v-if="!loading" class="text-sm text-gray-600">
            共找到 {{ totalBooks }} 本图书
            <span v-if="totalBooks > 0">
              ，显示第 {{ startIndex }}-{{ endIndex }} 本
            </span>
          </div>
        </div>
        
        <!-- 筛选条件清除 -->
        <div v-if="searchQuery || selectedCategory" class="mb-4">
          <Button 
            label="清除筛选" 
            icon="pi pi-times" 
            severity="secondary" 
            size="small"
            @click="clearFilters"
          />
        </div>
      </div>
      
      <!-- 加载状态 -->
      <div v-if="loading" class="flex justify-center items-center py-20">
        <div class="flex flex-col items-center gap-4">
          <ProgressSpinner style="width: 50px; height: 50px" strokeWidth="4" />
          <p class="text-gray-600">正在加载图书...</p>
        </div>
      </div>
      
      <!-- 错误状态 -->
      <div v-else-if="error" class="flex justify-center py-20">
        <Message severity="error" :closable="false">
          <div class="flex flex-col items-center gap-4">
            <h3 class="font-bold">加载失败</h3>
            <p class="text-sm">{{ error }}</p>
            <Button label="重试" @click="fetchBooks" />
          </div>
        </Message>
      </div>
      
      <!-- 空状态 -->
      <div v-else-if="!hasBooks" class="text-center py-20">
        <div class="text-8xl mb-6">📚</div>
        <h3 class="text-2xl font-semibold mb-4">暂无图书</h3>
        <p class="text-gray-600 mb-6">
          <span v-if="searchQuery || selectedCategory">
            没有找到符合条件的图书，请尝试其他搜索条件
          </span>
          <span v-else>
            图书库存为空，请稍后再来看看
          </span>
        </p>
        <Button v-if="searchQuery || selectedCategory" label="查看所有图书" @click="clearFilters" />
      </div>
      
      <!-- 图书网格 -->
      <div v-else>
        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 2xl:grid-cols-6 gap-6 mb-8">
          <BookCard 
            v-for="book in books" 
            :key="book.id" 
            :book="book"
            class="transform transition-transform hover:scale-105"
            @showDetail="handleShowDetail"
          />
        </div>
        
        <!-- 分页 -->
        <div v-if="totalPages > 1" class="flex justify-center mt-12">
          <Paginator 
            :rows="pageSize"
            :totalRecords="totalBooks"
            :first="(currentPage - 1) * pageSize"
            @page="handlePageChange($event.page + 1)"
            template="FirstPageLink PrevPageLink PageLinks NextPageLink LastPageLink"
          />
        </div>
      </div>
    </div>
    
    <!-- 书籍详情弹窗 -->
    <BookDetail 
      :book="selectedBook"
      :visible="showBookDetail"
      @update:visible="showBookDetail = $event"
      @book-updated="handleBookUpdated"
    />
  </div>
</template>