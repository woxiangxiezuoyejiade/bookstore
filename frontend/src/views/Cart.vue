<template>
  <div class="min-h-screen bg-gray-50 w-full">
    <div class="container mx-auto px-6 py-10">
      <!-- 页面标题 -->
      <div class="mb-10">
        <h1 class="text-4xl font-bold text-gray-900 mb-3">购物车</h1>
        <p class="text-gray-600 text-lg">管理您的购物清单</p>
      </div>

      <!-- 购物车内容 -->
      <div v-if="!loading && cartItems.length > 0" class="grid grid-cols-1 lg:grid-cols-4 gap-10">
        <!-- 左侧商品列表区 -->
        <div class="lg:col-span-3">
          <div class="bg-white rounded-xl shadow-lg border border-gray-100">
            <!-- 全选操作栏 -->
            <div class="px-8 py-6 border-b border-gray-200 bg-gray-50 rounded-t-xl">
              <div class="flex items-center justify-between">
                <div class="flex items-center">
                  <input 
                    type="checkbox"
                    :checked="isAllSelected"
                    @change="toggleSelectAll($event.target.checked)"
                    :indeterminate.prop="selectedItems.length > 0 && selectedItems.length < cartItems.length"
                    class="mr-4 w-4 h-4 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 focus:ring-2"
                    id="selectAll"
                  />
                  <label for="selectAll" class="text-gray-800 font-medium text-lg">全选 ({{ cartItems.length }}件商品)</label>
                </div>
                <div class="flex items-center space-x-4">
                  <Button 
                    severity="danger" 
                    size="small" 
                    :disabled="selectedItems.length === 0"
                    @click.stop="batchRemove"
                    label="删除选中"
                    icon="pi pi-trash"
                    class="px-4 py-2"
                  />
                  <Button 
                    severity="secondary" 
                    size="small" 
                    @click.stop="clearCart"
                    label="清空购物车"
                    icon="pi pi-times-circle"
                    outlined
                    class="px-4 py-2"
                  />
                </div>
              </div>
            </div>

            <!-- 商品列表 -->
            <div class="divide-y divide-gray-100">
              <div 
                v-for="item in cartItems" 
                :key="item.id"
                class="px-8 py-8 hover:bg-gray-50 transition-all duration-200"
              >
                <div class="flex items-center space-x-6">
                  <!-- 选择框 -->
                  <input 
                    type="checkbox"
                    v-model="item.selected"
                    :id="`item-${item.id}`"
                    class="flex-shrink-0 w-4 h-4 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 focus:ring-2"
                  />

                  <!-- 商品图片 -->
                  <div class="w-24 h-24 flex-shrink-0">
                    <img 
                      :src="item.image_url || '/placeholder-book.jpg'" 
                      :alt="item.title"
                      class="w-full h-full object-cover rounded-lg border-2 border-gray-200 shadow-sm"
                    />
                  </div>

                  <!-- 商品信息 -->
                  <div class="flex-1 min-w-0 space-y-2">
                    <h3 class="text-xl font-semibold text-gray-900 truncate">{{ item.title }}</h3>
                    <p class="text-gray-600">作者：{{ item.author }}</p>
                    <p class="text-gray-600">出版社：{{ item.publisher }}</p>
                    <div class="flex items-center space-x-3">
                      <span class="text-2xl font-bold text-red-600">¥{{ item.price }}</span>
                      <span class="text-gray-400 line-through" v-if="item.original_price && item.original_price > item.price">
                        ¥{{ item.original_price }}
                      </span>
                    </div>
                    <p class="text-sm text-gray-500">库存：{{ item.stock }}件</p>
                  </div>

                  <!-- 数量显示（固定，不可修改） -->
                  <div class="flex-shrink-0 text-center px-6">
                    <div class="bg-gray-100 rounded-lg px-4 py-3">
                      <p class="text-sm text-gray-600 mb-1">数量</p>
                      <p class="text-2xl font-bold text-gray-900">{{ item.quantity }}</p>
                    </div>
                  </div>

                  <!-- 小计 -->
                  <div class="flex-shrink-0 text-right px-6">
                    <p class="text-sm text-gray-600 mb-1">小计</p>
                    <p class="text-2xl font-bold text-gray-900">¥{{ (item.price * item.quantity).toFixed(2) }}</p>
                  </div>

                  <!-- 删除按钮 -->
                  <div class="flex-shrink-0">
                    <Button 
                      severity="danger" 
                      size="small" 
                      @click.stop="removeItem(item.id)"
                      :loading="deleting"
                      icon="pi pi-trash"
                      text
                      class="w-10 h-10"
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 右侧结算汇总区 -->
        <div class="lg:col-span-1">
          <div class="bg-white rounded-xl shadow-lg border border-gray-100 p-8 sticky top-8">
            <h3 class="text-2xl font-semibold text-gray-900 mb-6">结算信息</h3>
            
            <!-- 商品统计 -->
            <div class="space-y-4 mb-8">
              <div class="flex justify-between text-lg">
                <span class="text-gray-600">商品件数</span>
                <span class="font-semibold">{{ totalQuantity }}件</span>
              </div>
              <div class="flex justify-between text-lg">
                <span class="text-gray-600">商品总价</span>
                <span class="font-semibold">¥{{ totalAmount.toFixed(2) }}</span>
              </div>
              <div class="flex justify-between text-lg">
                <span class="text-gray-600">运费</span>
                <span class="font-semibold text-green-600">免费</span>
              </div>
              <Divider />
              <div class="flex justify-between text-2xl font-bold">
                <span class="text-gray-900">合计</span>
                <span class="text-red-600">¥{{ totalAmount.toFixed(2) }}</span>
              </div>
            </div>
            
            <!-- 去结算按钮 -->
            <Button 
              severity="primary" 
              size="large" 
              class="w-full mb-6 py-4 text-lg"
              @click="showCheckoutDialog"
              :disabled="selectedItems.length === 0"
              :label="`立即结算 (${selectedItems.length})`"
              icon="pi pi-shopping-cart"
            />
            
            <!-- 继续购物 -->
            <Button 
              severity="secondary" 
              size="large" 
              class="w-full py-4 text-lg"
              @click="$router.push('/')"
              label="继续购物"
              icon="pi pi-arrow-left"
              outlined
            />
          </div>
        </div>
      </div>

      <!-- 空购物车状态 -->
      <div v-else-if="!loading && cartItems.length === 0" class="text-center py-20">
        <div class="max-w-md mx-auto">
          <div class="text-8xl mb-8">🛒</div>
          <h3 class="text-2xl font-semibold text-gray-900 mb-4">购物车是空的</h3>
          <p class="text-gray-600 mb-8 text-lg">快去挑选您喜欢的图书吧！</p>
          <Button severity="primary" size="large" @click="$router.push('/books')" label="去购物" icon="pi pi-shopping-bag" class="px-8 py-4 text-lg" />
        </div>
      </div>

      <!-- 加载状态 -->
      <div v-else class="text-center py-20">
        <ProgressSpinner style="width: 60px; height: 60px" />
        <p class="text-gray-600 mt-6 text-lg">加载中...</p>
      </div>
    </div>

    <!-- 结算弹窗 -->
    <Dialog 
      v-model:visible="checkoutDialogVisible" 
      modal 
      header="确认订单" 
      :style="{ width: '50rem' }"
      class="checkout-dialog"
    >
      <div class="space-y-6">
        <!-- 选中商品列表 -->
        <div>
          <h4 class="text-lg font-semibold mb-4">订单商品</h4>
          <div class="border border-gray-200 rounded-lg">
            <div v-for="item in selectedItems" :key="item.id" class="flex items-center p-4 border-b border-gray-100 last:border-b-0">
              <img :src="item.image_url || '/placeholder-book.jpg'" :alt="item.title" class="w-16 h-16 object-cover rounded-lg mr-4" />
              <div class="flex-1">
                <h5 class="font-medium text-gray-900">{{ item.title }}</h5>
                <p class="text-gray-600 text-sm">{{ item.author }}</p>
                <div class="flex items-center justify-between mt-2">
                  <span class="text-red-600 font-semibold">¥{{ item.price }}</span>
                  <span class="text-gray-600">x{{ item.quantity }}</span>
                  <span class="font-semibold">¥{{ (item.price * item.quantity).toFixed(2) }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 收货地址选择 -->
        <div>
          <h4 class="text-lg font-semibold mb-4">收货地址</h4>
          <div v-if="addresses.length > 0">
            <div v-for="address in addresses" :key="address.id" class="border border-gray-200 rounded-lg p-4 mb-3 cursor-pointer hover:border-blue-500 transition-colors" :class="{ 'border-blue-500 bg-blue-50': selectedAddress?.id === address.id }" @click="selectedAddress = address">
              <div class="flex items-start">
                <RadioButton v-model="selectedAddress" :value="address" :inputId="`address-${address.id}`" class="mr-3 mt-1" />
                <div class="flex-1">
                  <div class="flex items-center mb-2">
                    <span class="font-medium text-gray-900 mr-2">{{ address.recipient_name }}</span>
                    <span class="text-gray-600">{{ address.phone }}</span>
                    <Tag v-if="address.is_default" value="默认" severity="success" class="ml-2" />
                  </div>
                  <p class="text-gray-700">{{ address.province }} {{ address.city }} {{ address.district }} {{ address.detailed_address }}</p>
                </div>
              </div>
            </div>
          </div>
          <div v-else class="text-center py-8 text-gray-500">
            <p>暂无收货地址</p>
            <Button label="添加地址" icon="pi pi-plus" text @click="$router.push('/profile/addresses')" class="mt-2" />
          </div>
        </div>

        <!-- 订单总计 -->
        <div class="bg-gray-50 rounded-lg p-4">
          <div class="flex justify-between items-center text-lg">
            <span class="font-medium">订单总计：</span>
            <span class="text-2xl font-bold text-red-600">¥{{ totalAmount.toFixed(2) }}</span>
          </div>
        </div>
      </div>

      <template #footer>
        <div class="flex justify-end space-x-3">
          <Button label="取消" severity="secondary" @click="checkoutDialogVisible = false" outlined />
          <Button 
            label="确认支付" 
            severity="primary" 
            @click="confirmCheckout"
            :loading="checkingOut"
            :disabled="!selectedAddress"
            icon="pi pi-credit-card"
          />
        </div>
      </template>
    </Dialog>

    <!-- Toast 消息提示 -->
    <Toast />
    
    <!-- 确认对话框 -->
    <ConfirmDialog />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useToast } from 'primevue/usetoast'
import { useConfirm } from 'primevue/useconfirm'
import Button from 'primevue/button'
import Checkbox from 'primevue/checkbox'
import Divider from 'primevue/divider'
import ProgressSpinner from 'primevue/progressspinner'
import Toast from 'primevue/toast'
import ConfirmDialog from 'primevue/confirmdialog'
import Dialog from 'primevue/dialog'
import RadioButton from 'primevue/radiobutton'
import Tag from 'primevue/tag'
import api from '../utils/api'

const router = useRouter()
const toast = useToast()
const confirm = useConfirm()

// 响应式数据
const cartItems = ref([])
const addresses = ref([])
const selectedAddress = ref(null)
const loading = ref(false)
const deleting = ref(false)
const clearing = ref(false)
const checkingOut = ref(false)
const checkoutDialogVisible = ref(false)

// 计算属性
const selectedItems = computed(() => {
  return cartItems.value.filter(item => item.selected)
})

const isAllSelected = computed(() => {
  return cartItems.value.length > 0 && cartItems.value.every(item => item.selected)
})

// 全选/取消全选
const toggleSelectAll = (checked) => {
  cartItems.value.forEach(item => {
    item.selected = checked
  })
}

const totalQuantity = computed(() => {
  return selectedItems.value.reduce((total, item) => total + item.quantity, 0)
})

const totalAmount = computed(() => {
  return selectedItems.value.reduce((total, item) => total + (item.price * item.quantity), 0)
})

// 获取购物车数据
const fetchCartData = async () => {
  loading.value = true
  try {
    const data = await api.get('/cart')
    // 保持现有的选择状态，只更新数据
    const existingSelections = {}
    cartItems.value.forEach(item => {
      existingSelections[item.id] = item.selected
    })
    
    cartItems.value = data.map(item => ({
      ...item,
      selected: existingSelections[item.id] || false
    }))
  } catch (error) {
    console.error('获取购物车数据失败:', error)
    toast.add({
      severity: 'error',
      summary: '网络错误',
      detail: error.message || '获取购物车数据失败',
      life: 3000
    })
  } finally {
    loading.value = false
  }
}

// 获取地址列表
const fetchAddresses = async () => {
  try {
    const data = await api.get('/addresses')
    addresses.value = data
    // 默认选择默认地址
    selectedAddress.value = data.find(addr => addr.is_default) || data[0] || null
  } catch (error) {
    console.error('获取地址失败:', error)
  }
}



// 删除商品
const removeItem = async (itemId) => {
  // 防止重复操作
  if (deleting.value) {
    return
  }

  confirm.require({
    message: '确定要从购物车中移除这件商品吗？',
    header: '确认删除',
    icon: 'pi pi-exclamation-triangle',
    rejectClass: 'p-button-secondary p-button-outlined',
    rejectLabel: '取消',
    acceptLabel: '确定删除',
    accept: async () => {
      deleting.value = true
      try {
        await api.delete(`/cart/remove/${itemId}`)
        await fetchCartData()
        toast.add({
          severity: 'success',
          summary: '成功',
          detail: '商品已从购物车中移除，库存已恢复',
          life: 2000
        })
      } catch (error) {
        console.error('删除商品失败:', error)
        toast.add({
          severity: 'error',
          summary: '删除失败',
          detail: error.message || '删除失败，请重试',
          life: 3000
        })
      } finally {
        deleting.value = false
      }
      // 手动关闭确认对话框
      confirm.close()
    },
    reject: () => {
      // 用户取消删除，什么都不做
      confirm.close()
    }
  })
}

// 批量删除选中商品
const batchRemove = async () => {
  if (selectedItems.value.length === 0) {
    toast.add({
      severity: 'warn',
      summary: '提示',
      detail: '请先选择要删除的商品',
      life: 2000
    })
    return
  }

  // 防止重复操作
  if (deleting.value) {
    return
  }

  confirm.require({
    message: `确定要删除选中的 ${selectedItems.value.length} 件商品吗？`,
    header: '确认删除',
    icon: 'pi pi-exclamation-triangle',
    rejectClass: 'p-button-secondary p-button-outlined',
    rejectLabel: '取消',
    acceptLabel: '确定删除',
    accept: async () => {
      deleting.value = true
      try {
        const deletePromises = selectedItems.value.map(item => 
          api.delete(`/cart/remove/${item.id}`)
        )

        await Promise.all(deletePromises)
        await fetchCartData()
        toast.add({
          severity: 'success',
          summary: '成功',
          detail: '选中商品已删除，库存已恢复',
          life: 2000
        })
      } catch (error) {
        console.error('批量删除失败:', error)
        toast.add({
          severity: 'error',
          summary: '删除失败',
          detail: error.message || '删除失败，请重试',
          life: 3000
        })
      } finally {
        deleting.value = false
      }
      // 手动关闭确认对话框
      confirm.close()
    },
    reject: () => {
      // 用户取消删除，什么都不做
      confirm.close()
    }
  })
}

// 清空购物车
const clearCart = async () => {
  if (cartItems.value.length === 0) {
    toast.add({
      severity: 'info',
      summary: '提示',
      detail: '购物车已经是空的',
      life: 2000
    })
    return
  }

  // 防止重复操作
  if (clearing.value) {
    return
  }

  confirm.require({
    message: `确定要清空购物车吗？这将移除所有 ${cartItems.value.length} 件商品。`,
    header: '确认清空',
    icon: 'pi pi-exclamation-triangle',
    rejectClass: 'p-button-secondary p-button-outlined',
    rejectLabel: '取消',
    acceptLabel: '确定清空',
    accept: async () => {
      clearing.value = true
      try {
        await api.delete('/cart/clear')
        await fetchCartData()
        toast.add({
          severity: 'success',
          summary: '成功',
          detail: '购物车已清空，库存已恢复',
          life: 2000
        })
      } catch (error) {
        console.error('清空购物车失败:', error)
        toast.add({
          severity: 'error',
          summary: '清空失败',
          detail: error.message || '清空失败，请重试',
          life: 3000
        })
      } finally {
        clearing.value = false
      }
      // 手动关闭确认对话框
      confirm.close()
    },
    reject: () => {
      // 用户取消清空，什么都不做
      confirm.close()
    }
  })
}

// 显示结算弹窗
const showCheckoutDialog = () => {
  if (selectedItems.value.length === 0) {
    toast.add({
      severity: 'warn',
      summary: '提示',
      detail: '请先选择要结算的商品',
      life: 2000
    })
    return
  }
  
  fetchAddresses()
  checkoutDialogVisible.value = true
}

// 确认结算
const confirmCheckout = async () => {
  if (!selectedAddress.value) {
    toast.add({
      severity: 'warn',
      summary: '提示',
      detail: '请选择收货地址',
      life: 2000
    })
    return
  }

  checkingOut.value = true
  try {
    const orderData = {
      items: selectedItems.value.map(item => ({
        book_id: item.book?.id || item.book_id,
        quantity: item.quantity,
        price: item.book?.price || item.price
      })),
      address_id: selectedAddress.value.id
    }

    const result = await api.post('/orders', orderData)
    
    // 购买成功后，从购物车中移除已购买的商品（不影响库存）
    const removePromises = selectedItems.value.map(item => 
      api.delete(`/cart/remove/${item.id}`, { params: { restore_stock: false } })
    )
    
    await Promise.all(removePromises)
    await fetchCartData()
    
    checkoutDialogVisible.value = false
    
    toast.add({
      severity: 'success',
      summary: '购买成功',
      detail: `订单已创建，订单号：${result.id || result.order?.id}`,
      life: 3000
    })
    
    // 跳转到订单页面
    router.push('/orders')
  } catch (error) {
    console.error('结算失败:', error)
    toast.add({
      severity: 'error',
      summary: '结算失败',
      detail: error.message || '结算失败，请重试',
      life: 3000
    })
  } finally {
    checkingOut.value = false
  }
}

// 页面挂载时获取数据
onMounted(() => {
  fetchCartData()
})
</script>

<style scoped>
@reference "tailwindcss";

/* 自定义样式 */
.checkout-dialog .p-dialog-content {
  padding: 2rem;
}

.checkout-dialog .p-dialog-footer {
  padding: 1.5rem 2rem;
  border-top: 1px solid #e5e7eb;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .container {
    @apply px-4;
  }
  
  .grid {
    @apply grid-cols-1 gap-6;
  }
  
  .checkout-dialog {
    width: 95vw !important;
  }
}

/* 商品卡片悬停效果 */
.hover\:bg-gray-50:hover {
  background-color: #f9fafb;
  transform: translateY(-1px);
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

/* 按钮样式增强 */
.p-button {
  transition: all 0.2s ease-in-out;
}

.p-button:hover {
  transform: translateY(-1px);
}
</style>