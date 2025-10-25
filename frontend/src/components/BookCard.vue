<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useCartStore } from '../stores/cart'
import { useUserStore } from '../stores/user'
import api from '../utils/api'

const props = defineProps({
  book: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['showDetail'])

const router = useRouter()
const cartStore = useCartStore()
const userStore = useUserStore()

// 计算属性
const isInCart = computed(() => cartStore.isInCart(props.book.id))
const isAuthenticated = computed(() => userStore.isAuthenticated)
const displayPrice = computed(() => {
  return props.book.promotion_price || props.book.price
})
const hasPromotion = computed(() => {
  return props.book.promotion_price && props.book.promotion_price < props.book.price
})
const promotionType = computed(() => {
  return props.book.current_promotion?.type || null
})
const isDiscount = computed(() => {
  return promotionType.value === 'discount'
})
const isSpecialPrice = computed(() => {
  return promotionType.value === 'special_price'
})
const promotionLabel = computed(() => {
  if (isDiscount.value) return '折扣'
  if (isSpecialPrice.value) return '特价'
  return '促销'
})
const promotionSeverity = computed(() => {
  if (isDiscount.value) return 'warn'
  if (isSpecialPrice.value) return 'danger'
  return 'success'
})

// 方法
const showDetail = async () => {
  try {
    // 调用 get_book API 来触发浏览历史记录
    const response = await api.get(`/books/${props.book.id}`)
    // 发送完整的书籍信息给父组件
    emit('showDetail', response)
  } catch (error) {
    console.error('获取书籍详情失败:', error)
    // 如果API调用失败，仍然使用原有数据
    emit('showDetail', props.book)
  }
}

const getCategoryLabel = (category) => {
  const categoryMap = {
    'FICTION': '小说',
    'SCIENCE_FICTION': '科幻',
    'FANTASY': '奇幻',
    'MYSTERY': '悬疑',
    'BIOGRAPHY': '传记',
    'HISTORY': '历史',
    'TECHNOLOGY': '科技',
    'PHILOSOPHY': '哲学'
  }
  return categoryMap[category] || category
}
</script>

<template>
  <Card class="hover:shadow-lg transition-all duration-300 cursor-pointer group h-full flex flex-col">
    <!-- 图书封面 -->
    <template #header>
      <div class="relative overflow-hidden" @click="showDetail">
        <img 
          :src="book.image_url || '/placeholder-book.jpg'" 
          :alt="book.title"
          class="w-full h-48 object-cover group-hover:scale-105 transition-transform duration-300"
        />
        <div v-if="hasPromotion" class="absolute top-2 right-2">
          <Tag :severity="promotionSeverity" :value="promotionLabel" class="animate-pulse" />
        </div>
        <!-- 促销角标 -->
        <div v-if="isDiscount" class="absolute top-0 left-0 w-0 h-0 border-l-[50px] border-l-orange-500 border-b-[50px] border-b-transparent">
          <span class="absolute -top-[35px] -left-[45px] text-white text-xs font-bold transform rotate-[-45deg]">折扣</span>
        </div>
        <div v-if="isSpecialPrice" class="absolute top-0 left-0 w-0 h-0 border-l-[50px] border-l-red-500 border-b-[50px] border-b-transparent">
          <span class="absolute -top-[35px] -left-[45px] text-white text-xs font-bold transform rotate-[-45deg]">特价</span>
        </div>
      </div>
    </template>
    
    <template #content>
      <div class="flex flex-col h-full">
        <div class="flex-1 space-y-3">
          <!-- 分类标签 -->
          <Tag :value="getCategoryLabel(book.category)" severity="info" class="text-xs" />
          
          <!-- 书名 -->
          <h3 class="font-bold text-lg line-clamp-2 hover:text-primary-600 transition-colors cursor-pointer" @click="showDetail">
            {{ book.title }}
          </h3>
          
          <!-- 作者 -->
          <p class="text-sm text-gray-600">{{ book.author }}</p>
          
          <!-- 描述 - 固定高度 -->
          <p class="text-sm text-gray-500 line-clamp-2 h-10">{{ book.description }}</p>
          
          <!-- 价格和促销 -->
          <div class="flex items-center gap-2 flex-wrap">
            <span class="text-lg font-bold" :class="{
              'text-primary-600': !hasPromotion,
              'text-orange-600 animate-bounce': isDiscount,
              'text-red-600 animate-bounce': isSpecialPrice
            }">¥{{ displayPrice.toFixed(2) }}</span>
            <span v-if="hasPromotion" class="text-sm text-gray-400 line-through">¥{{ book.price.toFixed(2) }}</span>
          </div>
          <!-- 促销标签区域 -->
          <div v-if="hasPromotion" class="flex items-center gap-2 flex-wrap mt-1">
            <div v-if="isDiscount" class="flex items-center gap-1">
              <span class="text-xs px-2 py-1 bg-gradient-to-r from-orange-400 to-orange-600 text-white rounded-full font-bold animate-pulse">
                🔥 {{ Math.round((1 - displayPrice / book.price) * 100) }}% OFF
              </span>
              <span class="text-xs text-orange-600 font-medium">限时折扣</span>
            </div>
            <div v-if="isSpecialPrice" class="flex items-center gap-1">
              <span class="text-xs px-2 py-1 bg-gradient-to-r from-red-400 to-red-600 text-white rounded-full font-bold animate-pulse">
                💥 立减¥{{ (book.price - displayPrice).toFixed(2) }}
              </span>
              <span class="text-xs text-red-600 font-medium">特价优惠</span>
            </div>
          </div>
          
          <!-- 库存状态 -->
          <div class="flex items-center justify-between">
            <span class="text-sm" :class="book.stock > 0 ? 'text-green-600' : 'text-red-600'">
              {{ book.stock > 0 ? `库存: ${book.stock}` : '缺货' }}
            </span>
          </div>
        </div>
      </div>
    </template>
    
    <template #footer>
      <!-- 操作按钮 - 固定在底部 -->
      <div class="flex gap-2 mt-auto">
        <Button 
          label="查看详情"
          icon="pi pi-eye"
          class="flex-1"
          @click="showDetail"
        />
      </div>
    </template>
  </Card>
</template>

<style scoped>
.line-clamp-2 {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  overflow: hidden;
  -webkit-line-clamp: 2;
}
</style>