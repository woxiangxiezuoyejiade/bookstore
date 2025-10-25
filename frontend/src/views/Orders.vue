<template>
  <div class="min-h-screen bg-gray-50 p-6">
    <div class="max-w-7xl mx-auto">
      <!-- 页面标题 -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900 mb-2">我的订单</h1>
        <p class="text-gray-600">管理您的所有订单信息</p>
      </div>

      <!-- 订单状态筛选 -->
      <div class="bg-white rounded-lg shadow-sm p-6 mb-6">
        <div class="flex flex-wrap gap-4 items-center">
          <span class="text-sm font-medium text-gray-700">订单状态：</span>
          <div class="flex flex-wrap gap-2">
            <Button
              v-for="status in statusOptions"
              :key="status.value"
              :label="status.label"
              :severity="selectedStatus === status.value ? 'primary' : 'secondary'"
              :outlined="selectedStatus !== status.value"
              size="small"
              @click="filterByStatus(status.value)"
              class="transition-all duration-200"
            />
          </div>
        </div>
      </div>

      <!-- 订单列表 -->
      <div class="space-y-6">
        <!-- 加载状态 -->
        <div v-if="loading" class="flex justify-center py-12">
          <ProgressSpinner size="large" />
        </div>

        <!-- 空状态 -->
        <div v-else-if="orders.length === 0" class="text-center py-12">
          <div class="mb-4">
            <i class="pi pi-shopping-bag text-6xl text-gray-300"></i>
          </div>
          <h3 class="text-xl font-semibold text-gray-900 mb-2">暂无订单</h3>
          <p class="text-gray-600 mb-6">您还没有任何订单，快去购买商品吧！</p>
          <Button label="去购物" icon="pi pi-shopping-cart" @click="$router.push('/')" />
        </div>

        <!-- 订单卡片 -->
        <div v-else>
          <Card v-for="order in orders" :key="order.id" class="mb-6 shadow-sm hover:shadow-md transition-shadow duration-200">
            <template #header>
              <div class="p-6 pb-0">
                <div class="flex justify-between items-start mb-4">
                  <div>
                    <h3 class="text-lg font-semibold text-gray-900 mb-1">
                      订单号：{{ order.order_number }}
                    </h3>
                    <p class="text-sm text-gray-600">
                      下单时间：{{ formatDate(order.created_at) }}
                    </p>
                  </div>
                  <Tag
                    :value="getStatusLabel(order.status)"
                    :severity="getStatusSeverity(order.status)"
                    class="text-sm"
                  />
                </div>
              </div>
            </template>

            <template #content>
              <div class="px-6">
                <!-- 订单商品列表 -->
                <div class="space-y-4 mb-6">
                  <div
                    v-for="item in order.items"
                    :key="item.id"
                    class="flex items-center space-x-4 p-4 bg-gray-50 rounded-lg"
                  >
                    <img
                      :src="item.book?.image_url || '/placeholder-book.jpg'"
                      :alt="item.book?.title"
                      class="w-16 h-20 object-cover rounded-md shadow-sm"
                    />
                    <div class="flex-1">
                      <h4 class="font-medium text-gray-900 mb-1">
                        {{ item.book?.title || '未知图书' }}
                      </h4>
                      <p class="text-sm text-gray-600 mb-2">
                        作者：{{ item.book?.author || '未知作者' }}
                      </p>
                      <div class="flex items-center space-x-4 text-sm">
                        <span class="text-gray-600">数量：{{ item.quantity }}</span>
                        <span class="text-gray-600">单价：¥{{ item.price.toFixed(2) }}</span>
                        <span class="font-medium text-gray-900">小计：¥{{ item.subtotal.toFixed(2) }}</span>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- 收货地址 -->
                <div v-if="order.address" class="mb-6 p-4 bg-blue-50 rounded-lg">
                  <h5 class="font-medium text-gray-900 mb-2 flex items-center">
                    <i class="pi pi-map-marker mr-2 text-blue-600"></i>
                    收货地址
                  </h5>
                  <div class="text-sm text-gray-700">
                    <p class="mb-1">
                      <span class="font-medium">{{ order.address.recipient_name }}</span>
                      <span class="ml-2">{{ order.address.phone }}</span>
                    </p>
                    <p>{{ order.address.full_address }}</p>
                  </div>
                </div>

                <!-- 订单总计 -->
                <div class="flex justify-between items-center pt-4 border-t border-gray-200">
                  <div class="text-sm text-gray-600">
                    共 {{ order.items.length }} 件商品
                  </div>
                  <div class="text-right">
                    <p class="text-lg font-semibold text-gray-900">
                      总计：¥{{ order.total_amount.toFixed(2) }}
                    </p>
                  </div>
                </div>
              </div>
            </template>

            <template #footer>
              <div class="px-6 pb-6">
                <div class="flex justify-end space-x-3">
                  <Button
                    label="查看详情"
                    icon="pi pi-eye"
                    severity="secondary"
                    outlined
                    size="small"
                    @click="viewOrderDetail(order.id)"
                  />
                  
                  <Button
                    v-if="order.status === 'pending'"
                    label="立即支付"
                    icon="pi pi-credit-card"
                    severity="success"
                    size="small"
                    @click="payOrder(order.id)"
                  />
                  
                  <Button
                    v-if="order.status === 'pending'"
                    label="取消订单"
                    icon="pi pi-times"
                    severity="danger"
                    outlined
                    size="small"
                    @click="cancelOrder(order.id)"
                  />
                  
                  <Button
                    v-if="order.status === 'shipped'"
                    label="确认收货"
                    icon="pi pi-check"
                    severity="success"
                    size="small"
                    @click="confirmReceipt(order.id)"
                  />
                  
                  <Button
                    v-if="order.status === 'completed'"
                    label="申请售后"
                    icon="pi pi-refresh"
                    severity="warning"
                    outlined
                    size="small"
                    @click="applyAfterSale(order.id)"
                  />
                  
                  <Button
                    v-if="order.status === 'completed'"
                    label="再次购买"
                    icon="pi pi-shopping-cart"
                    severity="primary"
                    outlined
                    size="small"
                    @click="buyAgain(order.id)"
                  />

                  <Button
                    v-if="order.status === 'completed' || order.status === 'cancelled'"
                    label="删除订单"
                    icon="pi pi-trash"
                    severity="danger"
                    size="small"
                    outlined
                    @click="deleteOrder(order.id)"
                  />
                </div>
              </div>
            </template>
          </Card>
        </div>
      </div>

      <!-- 分页 -->
      <div v-if="pagination.pages > 1" class="flex justify-center mt-8">
        <Paginator
          v-model:first="first"
          :rows="pagination.per_page"
          :totalRecords="pagination.total"
          @page="onPageChange"
          class="bg-white rounded-lg shadow-sm"
        />
      </div>
    </div>

    <!-- 申请售后对话框 -->
    <Dialog 
      v-model:visible="showAfterSaleDialog" 
      modal 
      header="申请售后" 
      :style="{ width: '600px' }"
    >
      <div class="space-y-6">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">售后类型</label>
          <Dropdown
            v-model="afterSaleForm.type"
            :options="afterSaleTypeOptions"
            optionLabel="label"
            optionValue="value"
            placeholder="请选择售后类型"
            class="w-full"
          />
        </div>
        
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">申请原因</label>
          <Textarea
            v-model="afterSaleForm.reason"
            placeholder="请详细描述售后原因"
            rows="4"
            class="w-full"
          />
        </div>
      </div>
      
      <template #footer>
        <Button label="取消" severity="secondary" @click="closeAfterSaleDialog" />
        <Button label="提交申请" @click="submitAfterSale" :loading="submittingAfterSale" />
      </template>
    </Dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '../utils/api'
import afterSaleService from '../services/afterSaleService'
import Button from 'primevue/button'
import Card from 'primevue/card'
import Tag from 'primevue/tag'
import ProgressSpinner from 'primevue/progressspinner'
import Paginator from 'primevue/paginator'
import Dialog from 'primevue/dialog'
import Dropdown from 'primevue/dropdown'
import Textarea from 'primevue/textarea'
import { useToast } from 'primevue/usetoast'

const router = useRouter()
const toast = useToast()

// 响应式数据
const orders = ref([])
const loading = ref(false)
const selectedStatus = ref('')
const first = ref(0)
const pagination = ref({
  page: 1,
  pages: 1,
  per_page: 10,
  total: 0
})

// 售后申请相关
const showAfterSaleDialog = ref(false)
const submittingAfterSale = ref(false)
const afterSaleForm = ref({
  order_id: null,
  type: '',
  reason: ''
})

const afterSaleTypeOptions = [
  { label: '退货退款', value: 'refund' },
  { label: '换货', value: 'exchange' },
  { label: '仅退款', value: 'refund_only' }
]

// 状态选项
const statusOptions = [
  { label: '全部', value: '' },
  { label: '待支付', value: 'pending' },
  { label: '已支付', value: 'paid' },
  { label: '已发货', value: 'shipped' },
  { label: '已完成', value: 'completed' },
  { label: '已取消', value: 'cancelled' }
]

// 计算属性
const currentPage = computed(() => Math.floor(first.value / pagination.value.per_page) + 1)

// 获取订单列表
const fetchOrders = async (page = 1, status = '') => {
  try {
    loading.value = true
    const params = {
      page,
      per_page: pagination.value.per_page
    }
    if (status) {
      params.status = status
    }
    
    const response = await api.get('/orders', { params })
    orders.value = response.orders || []
    pagination.value = response.pagination || pagination.value
  } catch (error) {
    console.error('获取订单列表失败:', error)
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: error.message || '获取订单列表失败，请重试',
      life: 3000
    })
  } finally {
    loading.value = false
  }
}

// 按状态筛选
const filterByStatus = (status) => {
  selectedStatus.value = status
  first.value = 0
  fetchOrders(1, status)
}

// 分页处理
const onPageChange = (event) => {
  first.value = event.first
  const page = Math.floor(event.first / event.rows) + 1
  fetchOrders(page, selectedStatus.value)
}

// 查看订单详情
const viewOrderDetail = (orderId) => {
  router.push(`/order/${orderId}`)
}

// 支付订单
const payOrder = async (orderId) => {
  try {
    await api.post(`/orders/${orderId}/pay`)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '支付成功',
      life: 3000
    })
    fetchOrders(currentPage.value, selectedStatus.value)
  } catch (error) {
    console.error('支付失败:', error)
    toast.add({
      severity: 'error',
      summary: '支付失败',
      detail: error.message || '支付失败，请重试',
      life: 3000
    })
  }
}

// 取消订单
const cancelOrder = async (orderId) => {
  try {
    await api.post(`/orders/${orderId}/cancel`)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '订单已取消',
      life: 3000
    })
    fetchOrders(currentPage.value, selectedStatus.value)
  } catch (error) {
    console.error('取消订单失败:', error)
    toast.add({
      severity: 'error',
      summary: '取消失败',
      detail: error.message || '取消订单失败，请重试',
      life: 3000
    })
  }
}

// 确认收货
const confirmReceipt = async (orderId) => {
  try {
    await api.post(`/orders/${orderId}/confirm`)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '确认收货成功',
      life: 3000
    })
    fetchOrders(currentPage.value, selectedStatus.value)
  } catch (error) {
    console.error('确认收货失败:', error)
    toast.add({
      severity: 'error',
      summary: '确认失败',
      detail: error.message || '确认收货失败，请重试',
      life: 3000
    })
  }
}

// 再次购买
const buyAgain = async (orderId) => {
  try {
    await api.post(`/orders/${orderId}/buy-again`)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '商品已添加到购物车',
      life: 3000
    })
    // 跳转到购物车页面
    router.push('/cart')
  } catch (error) {
    console.error('添加失败:', error)
    toast.add({
      severity: 'error',
      summary: '添加失败',
      detail: error.message || '添加到购物车失败，请重试',
      life: 3000
    })
  }
}

// 申请售后
const applyAfterSale = (orderId) => {
  afterSaleForm.value.order_id = orderId
  afterSaleForm.value.type = ''
  afterSaleForm.value.reason = ''
  showAfterSaleDialog.value = true
}

// 提交售后申请
const submitAfterSale = async () => {
  if (!afterSaleForm.value.type || !afterSaleForm.value.reason) {
    toast.add({
      severity: 'warn',
      summary: '提示',
      detail: '请填写完整的售后信息',
      life: 3000
    })
    return
  }

  try {
    submittingAfterSale.value = true
    await afterSaleService.applyAfterSale(afterSaleForm.value)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '售后申请提交成功',
      life: 3000
    })
    closeAfterSaleDialog()
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '申请失败',
      detail: error.message || '提交售后申请失败',
      life: 3000
    })
  } finally {
    submittingAfterSale.value = false
  }
}

// 关闭售后申请对话框
const closeAfterSaleDialog = () => {
  showAfterSaleDialog.value = false
  afterSaleForm.value = {
    order_id: null,
    type: '',
    reason: ''
  }
}

// 格式化日期
const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 获取状态标签
const getStatusLabel = (status) => {
  const statusMap = {
    pending: '待支付',
    paid: '已支付',
    processing: '处理中',
    shipped: '已发货',
    completed: '已完成',
    cancelled: '已取消',
    refunding: '退款中',
    refunded: '已退款'
  }
  return statusMap[status] || status
}

// 获取状态颜色
const getStatusSeverity = (status) => {
  const severityMap = {
    pending: 'warning',
    paid: 'info',
    processing: 'primary',
    shipped: 'primary',
    completed: 'success',
    cancelled: 'danger',
    refunding: 'warning',
    refunded: 'secondary'
  }
  return severityMap[status] || 'secondary'
}

// 组件挂载时获取订单列表
onMounted(() => {
  fetchOrders()
})

const deleteOrder = async (orderId) => {
  try {
    await api.delete(`/orders/${orderId}`)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '订单已删除',
      life: 3000
    })
    fetchOrders(currentPage.value, selectedStatus.value)
  } catch (error) {
    console.error('删除订单失败:', error)
    toast.add({
      severity: 'error',
      summary: '删除失败',
      detail: error.message || '删除订单失败，请重试',
      life: 3000
    })
  }
}
</script>

<style scoped>
/* 自定义样式 */
.p-card {
  border: 1px solid #e5e7eb;
}

.p-card:hover {
  border-color: #d1d5db;
}

.p-button-sm {
  padding: 0.5rem 1rem;
  font-size: 0.875rem;
}

.p-tag {
  font-weight: 500;
}
</style>