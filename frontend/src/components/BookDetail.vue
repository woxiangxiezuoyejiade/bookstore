<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useCartStore } from '../stores/cart'
import { useUserStore } from '../stores/user'
import { useToast } from 'primevue/usetoast'
import orderService from '../services/orderService'
import addressService from '../services/addressService'

import Galleria from 'primevue/galleria';

const props = defineProps({
  book: {
    type: Object,
    default: null
  },
  visible: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:visible', 'book-updated'])

const router = useRouter()
const cartStore = useCartStore()
const userStore = useUserStore()
const toast = useToast()

const quantity = ref(1)
const selectedImageIndex = ref(0)
const showImageGallery = ref(false)

// 订单确认弹窗相关
const showOrderDialog = ref(false)
const orderPreview = ref(null)
const addresses = ref([])
const selectedAddress = ref(null)
const loadingAddresses = ref(false)
const loadingOrderPreview = ref(false)
const creatingOrder = ref(false)

// 计算属性
const isAuthenticated = computed(() => userStore.isAuthenticated)
const displayPrice = computed(() => {
  return props.book?.promotion_price || props.book?.price || 0
})
const hasPromotion = computed(() => {
  return props.book?.promotion_price && props.book.promotion_price < props.book.price
})
const promotionType = computed(() => {
  return props.book?.current_promotion?.type || null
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
const bookImages = computed(() => {
  if (!props.book?.images || props.book.images.length === 0) {
    return [props.book?.image_url || '/placeholder-book.jpg']
  }
  return props.book.images.map(img => img.url)
})

// 订单总价计算
const orderTotal = computed(() => {
  return displayPrice.value * quantity.value
})

// 方法
const closeDialog = () => {
  emit('update:visible', false)
  resetOrderDialog()
}

const resetOrderDialog = () => {
  showOrderDialog.value = false
  orderPreview.value = null
  selectedAddress.value = null
  addresses.value = []
}

const addToCart = async () => {
  if (!isAuthenticated.value) {
    router.push({ name: 'auth' })
    return
  }
  
  if (props.book.stock < quantity.value) {
    toast.add({
      severity: 'error',
      summary: '库存不足',
      detail: `当前库存仅剩 ${props.book.stock} 本`,
      life: 3000
    })
    return
  }
  
  try {
    await cartStore.addToCart(props.book.id, quantity.value)
    
    // 更新本地库存显示
    if (props.book) {
      props.book.stock -= quantity.value
      emit('book-updated', props.book)
    }
    
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '商品已添加到购物车',
      life: 3000
    })
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: error.response?.data?.message || '添加到购物车失败',
      life: 3000
    })
  }
}

const buyNow = async () => {
  if (!isAuthenticated.value) {
    router.push({ name: 'auth' })
    return
  }
  
  if (props.book.stock < quantity.value) {
    toast.add({
      severity: 'error',
      summary: '库存不足',
      detail: `当前库存仅剩 ${props.book.stock} 本`,
      life: 3000
    })
    return
  }
  
  // 显示订单确认弹窗
  showOrderDialog.value = true
  await loadAddresses()
}

const loadAddresses = async () => {
  loadingAddresses.value = true
  try {
    const response = await addressService.getAddresses()
    // 修复：直接使用response，确保是数组
    addresses.value = Array.isArray(response) ? response : []
    
    // 自动选择默认地址
    const defaultAddress = addresses.value.find(addr => addr.is_default)
    if (defaultAddress) {
      selectedAddress.value = defaultAddress
      await createOrderPreview()
    } else if (addresses.value.length === 0) {
      // 没有地址，提示用户添加
      toast.add({
        severity: 'warn',
        summary: '提示',
        detail: '请先添加收货地址',
        life: 3000
      })
    }
  } catch (error) {
    // 确保在错误情况下addresses也是数组
    addresses.value = []
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: '获取地址列表失败',
      life: 3000
    })
  } finally {
    loadingAddresses.value = false
  }
}

const createOrderPreview = async () => {
  if (!selectedAddress.value) return
  
  loadingOrderPreview.value = true
  try {
    const orderData = {
      items: [{
        book_id: props.book.id,
        quantity: quantity.value,
        price: displayPrice.value
      }],
      address_id: selectedAddress.value.id
    }
    
    const response = await orderService.createOrderPreview(orderData)
    orderPreview.value = response  // 修复：直接使用response，不是response.data
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: error.response?.data?.message || '创建订单预览失败',
      life: 3000
    })
  } finally {
    loadingOrderPreview.value = false
  }
}

const onAddressChange = () => {
  if (selectedAddress.value) {
    createOrderPreview()
  }
}

const confirmOrder = async () => {
  if (!selectedAddress.value || !orderPreview.value) return
  
  creatingOrder.value = true
  try {
    const orderData = {
      items: orderPreview.value.items.map(item => ({
        book_id: item.book_id,
        quantity: item.quantity,
        price: item.price
      })),
      address_id: selectedAddress.value.id,
      total_amount: orderPreview.value.final_amount
    }
    
    const response = await orderService.createOrder(orderData)
    
    // 更新本地库存显示
    if (props.book) {
      props.book.stock -= quantity.value
      emit('book-updated', props.book)
    }
    
    // 关闭所有弹窗
    closeDialog()
    
    // 显示成功提示弹窗
    toast.add({
      severity: 'success',
      summary: '订单创建成功！',
      detail: `订单号：${response.order.id}，您可以在"我的订单"中查看订单详情`,
      life: 5000
    })
    
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '订单创建失败',
      detail: error.message || '请稍后重试',
      life: 3000
    })
  } finally {
    creatingOrder.value = false
  }
}

const goToAddressPage = () => {
  closeDialog()
  router.push({ name: 'address' })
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

const showImageInGallery = (index) => {
  selectedImageIndex.value = index
  showImageGallery.value = true
}
</script>

<template>
  <Dialog 
    :visible="visible" 
    @update:visible="closeDialog"
    modal 
    :style="{ width: '90vw', maxWidth: '800px' }"
    :closable="true"
  >
    <template #header>
      <h3 class="text-xl font-bold">图书详情</h3>
    </template>
    
    <div v-if="book" class="space-y-6">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <!-- 图片轮播 -->
        <div class="space-y-4">
          <Carousel 
            :value="bookImages" 
            :numVisible="1" 
            :numScroll="1" 
            :showIndicators="bookImages.length > 1"
            :showNavigators="bookImages.length > 1"
            class="w-full"
          >
            <template #item="{ data, index }">
              <div class="relative">
                <img 
                  :src="data" 
                  :alt="`${book.title} - 图片 ${index + 1}`"
                  class="w-full h-80 object-cover rounded-lg cursor-pointer hover:opacity-90 transition-opacity"
                  @click="showImageInGallery(index)"
                />
                <div class="absolute top-2 right-2">
                  <Button 
                    icon="pi pi-search-plus" 
                    severity="secondary" 
                    size="small" 
                    rounded 
                    @click="showImageInGallery(index)"
                  />
                </div>
              </div>
            </template>
          </Carousel>
        </div>
        
        <!-- 图书信息 -->
        <div class="space-y-4">
          <!-- 分类标签 -->
          <Tag :value="getCategoryLabel(book.category)" severity="info" />
          
          <!-- 书名 -->
          <h2 class="text-2xl font-bold">{{ book.title }}</h2>
          
          <!-- 作者 -->
          <p class="text-lg text-gray-600">作者：{{ book.author }}</p>
          
          <!-- 价格 -->
          <div class="space-y-3">
            <div class="flex items-center gap-3 flex-wrap">
              <span class="text-3xl font-bold" :class="{
                'text-primary-600': !hasPromotion,
                'text-orange-600 animate-pulse': isDiscount,
                'text-red-600 animate-pulse': isSpecialPrice
              }">¥{{ displayPrice.toFixed(2) }}</span>
              <span v-if="hasPromotion" class="text-xl text-gray-400 line-through">¥{{ book.price.toFixed(2) }}</span>
              <Tag v-if="hasPromotion" :severity="promotionSeverity" :value="promotionLabel" class="animate-bounce" />
            </div>
            
            <!-- 促销详情区域 -->
            <div v-if="hasPromotion" class="p-4 rounded-lg border-2 border-dashed" :class="{
              'bg-orange-50 border-orange-300': isDiscount,
              'bg-red-50 border-red-300': isSpecialPrice
            }">
              <div class="flex items-center gap-3 flex-wrap">
                <div v-if="isDiscount" class="flex items-center gap-2">
                  <span class="text-lg px-4 py-2 bg-gradient-to-r from-orange-400 to-orange-600 text-white rounded-lg font-bold animate-pulse">
                    🔥 限时折扣 {{ Math.round((1 - displayPrice / book.price) * 100) }}% OFF
                  </span>
                  <div class="text-orange-700">
                    <div class="font-medium">您节省了 ¥{{ (book.price - displayPrice).toFixed(2) }}</div>
                    <div class="text-sm">限时优惠，抓紧时间购买！</div>
                  </div>
                </div>
                <div v-if="isSpecialPrice" class="flex items-center gap-2">
                  <span class="text-lg px-4 py-2 bg-gradient-to-r from-red-400 to-red-600 text-white rounded-lg font-bold animate-pulse">
                    💥 特价优惠
                  </span>
                  <div class="text-red-700">
                    <div class="font-medium">立减 ¥{{ (book.price - displayPrice).toFixed(2) }}</div>
                    <div class="text-sm">特价商品，数量有限！</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 库存 -->
          <div class="flex items-center gap-2">
            <span class="text-sm font-medium">库存：</span>
            <span :class="book.stock > 0 ? 'text-green-600' : 'text-red-600'">
              {{ book.stock > 0 ? `${book.stock} 本` : '缺货' }}
            </span>
            <Tag v-if="book.stock <= 5 && book.stock > 0" severity="warn" value="库存紧张" />
          </div>
          
          <!-- 数量选择 -->
          <div class="flex items-center gap-2">
            <span class="text-sm font-medium">数量：</span>
            <InputNumber 
              v-model="quantity" 
              :min="1" 
              :max="book.stock" 
              :disabled="book.stock === 0"
              showButtons 
              buttonLayout="horizontal"
              class="w-32"
            />
          </div>
        </div>
      </div>
      
      <!-- 图书描述 -->
      <div class="space-y-2">
        <h4 class="text-lg font-semibold">图书简介</h4>
        <p class="text-gray-700 leading-relaxed">{{ book.description || '暂无描述' }}</p>
      </div>
    </div>
    
    <template #footer>
      <div class="flex gap-3 justify-end">
        <Button 
          label="取消" 
          severity="secondary" 
          @click="closeDialog"
        />
        <Button 
          label="加入购物车" 
          icon="pi pi-shopping-cart" 
          :disabled="book?.stock === 0 || book?.stock < quantity"
          @click="addToCart"
        />
        <Button 
          label="立即购买" 
          icon="pi pi-credit-card" 
          severity="success"
          :disabled="book?.stock === 0 || book?.stock < quantity"
          @click="buyNow"
        />
      </div>
    </template>
  </Dialog>
  
  <!-- 订单确认弹窗 -->
  <Dialog 
    v-model:visible="showOrderDialog"
    modal 
    :style="{ width: '90vw', maxWidth: '600px' }"
    header="确认订单"
    :closable="true"
  >
    <div class="space-y-6">
      <!-- 商品信息 -->
      <div class="border rounded-lg p-4">
        <h4 class="font-semibold mb-3">商品信息</h4>
        <div class="flex gap-4">
          <img :src="book?.image_url" :alt="book?.title" class="w-16 h-20 object-cover rounded" />
          <div class="flex-1">
            <h5 class="font-medium">{{ book?.title }}</h5>
            <p class="text-sm text-gray-600">{{ book?.author }}</p>
            <div class="flex justify-between items-center mt-2">
              <span class="text-lg font-bold text-primary-600">¥{{ displayPrice.toFixed(2) }}</span>
              <span class="text-sm text-gray-600">数量：{{ quantity }}</span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 地址选择 -->
      <div class="space-y-3">
        <div class="flex justify-between items-center">
          <h4 class="font-semibold">收货地址</h4>
          <Button 
            label="管理地址" 
            icon="pi pi-plus" 
            size="small" 
            severity="secondary"
            @click="goToAddressPage"
          />
        </div>
        
        <div v-if="loadingAddresses" class="text-center py-4">
          <ProgressSpinner style="width: 30px; height: 30px" />
          <p class="text-sm text-gray-600 mt-2">加载地址中...</p>
        </div>
        
        <div v-else-if="addresses.length === 0" class="text-center py-8 border-2 border-dashed border-gray-300 rounded-lg">
          <i class="pi pi-map-marker text-4xl text-gray-400 mb-3"></i>
          <p class="text-gray-600 mb-3">暂无收货地址</p>
          <Button label="添加地址" icon="pi pi-plus" @click="goToAddressPage" />
        </div>
        
        <div v-else class="space-y-2">
          <div 
            v-for="address in addresses" 
            :key="address.id"
            class="border rounded-lg p-3 cursor-pointer transition-colors"
            :class="{
              'border-primary-500 bg-primary-50': selectedAddress?.id === address.id,
              'border-gray-200 hover:border-gray-300': selectedAddress?.id !== address.id
            }"
            @click="selectedAddress = address; onAddressChange()"
          >
            <div class="flex justify-between items-start">
              <div class="flex-1">
                <div class="flex items-center gap-2">
                  <span class="font-medium">{{ address.recipient_name }}</span>
                  <span class="text-sm text-gray-600">{{ address.phone }}</span>
                  <Tag v-if="address.is_default" value="默认" severity="success" size="small" />
                </div>
                <p class="text-sm text-gray-600 mt-1">
                  {{ address.province }} {{ address.city }} {{ address.district }} {{ address.detailed_address }}
                </p>
              </div>
              <RadioButton 
                :modelValue="selectedAddress?.id" 
                :value="address.id" 
                @update:modelValue="selectedAddress = address; onAddressChange()"
              />
            </div>
          </div>
        </div>
      </div>
      
      <!-- 订单预览 -->
      <div v-if="orderPreview" class="border rounded-lg p-4 bg-gray-50">
        <h4 class="font-semibold mb-3">订单预览</h4>
        <div class="space-y-2 text-sm">
          <div class="flex justify-between">
            <span>商品总价：</span>
            <span>¥{{ orderPreview.total_amount.toFixed(2) }}</span>
          </div>
          <div class="flex justify-between">
            <span>运费：</span>
            <span class="text-green-600">免运费</span>
          </div>
          <hr class="my-2" />
          <div class="flex justify-between font-semibold text-lg">
            <span>实付金额：</span>
            <span class="text-primary-600">¥{{ orderPreview.final_amount.toFixed(2) }}</span>
          </div>
        </div>
      </div>
      
      <div v-if="loadingOrderPreview" class="text-center py-4">
        <ProgressSpinner style="width: 30px; height: 30px" />
        <p class="text-sm text-gray-600 mt-2">计算订单中...</p>
      </div>
    </div>
    
    <template #footer>
      <div class="flex gap-3 justify-end">
        <Button 
          label="取消" 
          severity="secondary" 
          @click="resetOrderDialog"
        />
        <Button 
          label="确认下单" 
          icon="pi pi-check" 
          severity="success"
          :disabled="!selectedAddress || !orderPreview || creatingOrder"
          :loading="creatingOrder"
          @click="confirmOrder"
        />
      </div>
    </template>
  </Dialog>
  
  <!-- 图片画廊 -->
  <Galleria 
    v-model:visible="showImageGallery"
    :value="bookImages"
    :activeIndex="selectedImageIndex"
    :numVisible="5"
    containerStyle="max-width: 90vw"
    :circular="true"
    :fullScreen="true"
    :showItemNavigators="true"
    :showThumbnails="bookImages.length > 1"
  >
    <template #item="{ item }">
      <img :src="item" :alt="book?.title" class="w-full h-full object-contain" />
    </template>
    <template #thumbnail="{ item }">
      <img :src="item" :alt="book?.title" class="w-full h-full object-cover" />
    </template>
  </Galleria>
</template>
