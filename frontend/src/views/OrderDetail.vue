<template>
  <div class="min-h-screen bg-gray-50 p-6">
    <div class="max-w-4xl mx-auto">
      <!-- 返回按钮 -->
      <div class="mb-6">
        <Button
          label="返回订单列表"
          icon="pi pi-arrow-left"
          severity="secondary"
          outlined
          @click="$router.push('/orders')"
          class="mb-4"
        />
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="flex justify-center py-12">
        <ProgressSpinner size="large" />
      </div>

      <!-- 订单详情 -->
      <div v-else-if="order" class="space-y-6">
        <!-- 订单基本信息 -->
        <Card class="shadow-sm">
          <template #header>
            <div class="p-6 pb-0">
              <div class="flex justify-between items-start">
                <div>
                  <h1 class="text-2xl font-bold text-gray-900 mb-2">
                    订单详情
                  </h1>
                  <p class="text-lg text-gray-700">
                    订单号：{{ order.order_number }}
                  </p>
                </div>
                <Tag
                  :value="getStatusLabel(order.status)"
                  :severity="getStatusSeverity(order.status)"
                  class="text-lg px-4 py-2"
                />
              </div>
            </div>
          </template>

          <template #content>
            <div class="px-6">
              <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <h3 class="text-sm font-medium text-gray-500 mb-2">下单时间</h3>
                  <p class="text-gray-900">{{ formatDate(order.created_at) }}</p>
                </div>
                <div>
                  <h3 class="text-sm font-medium text-gray-500 mb-2">更新时间</h3>
                  <p class="text-gray-900">{{ formatDate(order.updated_at) }}</p>
                </div>
                <div>
                  <h3 class="text-sm font-medium text-gray-500 mb-2">订单状态</h3>
                  <p class="text-gray-900">{{ getStatusLabel(order.status) }}</p>
                </div>
                <div>
                  <h3 class="text-sm font-medium text-gray-500 mb-2">订单总额</h3>
                  <p class="text-xl font-semibold text-gray-900">¥{{ order.total_amount.toFixed(2) }}</p>
                </div>
              </div>
            </div>
          </template>
        </Card>

        <!-- 收货地址信息 -->
        <Card v-if="order.address" class="shadow-sm">
          <template #header>
            <div class="p-6 pb-0">
              <h2 class="text-xl font-semibold text-gray-900 flex items-center">
                <i class="pi pi-map-marker mr-2 text-blue-600"></i>
                收货地址
              </h2>
            </div>
          </template>

          <template #content>
            <div class="px-6">
              <div class="bg-blue-50 rounded-lg p-4">
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <h3 class="text-sm font-medium text-gray-500 mb-1">收件人</h3>
                    <p class="text-gray-900">{{ order.address.recipient_name }}</p>
                  </div>
                  <div>
                    <h3 class="text-sm font-medium text-gray-500 mb-1">联系电话</h3>
                    <p class="text-gray-900">{{ order.address.phone }}</p>
                  </div>
                  <div class="md:col-span-2">
                    <h3 class="text-sm font-medium text-gray-500 mb-1">详细地址</h3>
                    <p class="text-gray-900">{{ order.address.full_address }}</p>
                  </div>
                  <div v-if="order.address.postal_code">
                    <h3 class="text-sm font-medium text-gray-500 mb-1">邮政编码</h3>
                    <p class="text-gray-900">{{ order.address.postal_code }}</p>
                  </div>
                </div>
              </div>
            </div>
          </template>
        </Card>

        <!-- 商品列表 -->
        <Card class="shadow-sm">
          <template #header>
            <div class="p-6 pb-0">
              <h2 class="text-xl font-semibold text-gray-900 flex items-center">
                <i class="pi pi-shopping-bag mr-2 text-green-600"></i>
                商品清单
              </h2>
            </div>
          </template>

          <template #content>
            <div class="px-6">
              <div class="space-y-4">
                <div
                  v-for="item in order.items"
                  :key="item.id"
                  class="flex items-center space-x-4 p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors duration-200"
                >
                  <img
                    :src="item.book?.image_url || '/placeholder-book.jpg'"
                    :alt="item.book?.title"
                    class="w-20 h-24 object-cover rounded-md shadow-sm"
                  />
                  <div class="flex-1">
                    <h4 class="text-lg font-medium text-gray-900 mb-2">
                      {{ item.book?.title || '未知图书' }}
                    </h4>
                    <p class="text-gray-600 mb-2">
                      作者：{{ item.book?.author || '未知作者' }}
                    </p>
                    <div class="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                      <div>
                        <span class="text-gray-500">数量：</span>
                        <span class="font-medium text-gray-900">{{ item.quantity }}</span>
                      </div>
                      <div>
                        <span class="text-gray-500">单价：</span>
                        <span class="font-medium text-gray-900">¥{{ item.price.toFixed(2) }}</span>
                      </div>
                      <div>
                        <span class="text-gray-500">小计：</span>
                        <span class="font-medium text-gray-900">¥{{ item.subtotal.toFixed(2) }}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- 订单总计 -->
              <div class="mt-6 pt-6 border-t border-gray-200">
                <div class="flex justify-between items-center">
                  <div class="text-gray-600">
                    共 {{ order.items.length }} 件商品
                  </div>
                  <div class="text-right">
                    <div class="text-sm text-gray-600 mb-1">商品总额</div>
                    <div class="text-2xl font-bold text-gray-900">
                      ¥{{ order.total_amount.toFixed(2) }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </template>
        </Card>

        <!-- 操作按钮 -->
        <Card class="shadow-sm">
          <template #content>
            <div class="px-6">
              <div class="flex flex-wrap gap-3 justify-center">
                <Button
                  v-if="order.status === 'pending'"
                  label="立即支付"
                  icon="pi pi-credit-card"
                  severity="success"
                  size="large"
                  @click="payOrder()"
                  class="min-w-32"
                />
                
                <Button
                  v-if="order.status === 'pending'"
                  label="取消订单"
                  icon="pi pi-times"
                  severity="danger"
                  outlined
                  size="large"
                  @click="cancelOrder()"
                  class="min-w-32"
                />
                
                <Button
                  v-if="order.status === 'shipped'"
                  label="确认收货"
                  icon="pi pi-check"
                  severity="success"
                  size="large"
                  @click="confirmReceipt()"
                  class="min-w-32"
                />
                
                <Button
                  v-if="order.status === 'paid'"
                  label="修改地址"
                  icon="pi pi-map-marker"
                  severity="info"
                  outlined
                  size="large"
                  @click="showAddressDialog()"
                  class="min-w-32"
                />
                
                <Button
                    v-if="order.status === 'completed'"
                    label="申请售后"
                    icon="pi pi-refresh"
                    severity="warning"
                    outlined
                    size="small"
                    @click="showAfterSaleDialog = true"
                />
                
                <Button
                  v-if="order.status === 'completed'"
                  label="再次购买"
                  icon="pi pi-shopping-cart"
                  severity="primary"
                  outlined
                  size="large"
                  @click="buyAgain()"
                  class="min-w-32"
                />
              </div>
            </div>
          </template>
        </Card>
      </div>

      <!-- 错误状态 -->
      <div v-else class="text-center py-12">
        <div class="mb-4">
          <i class="pi pi-exclamation-triangle text-6xl text-red-400"></i>
        </div>
        <h3 class="text-xl font-semibold text-gray-900 mb-2">订单不存在</h3>
        <p class="text-gray-600 mb-6">抱歉，找不到您要查看的订单信息。</p>
        <Button
          label="返回订单列表"
          icon="pi pi-arrow-left"
          @click="$router.push('/orders')"
        />
      </div>
    </div>

    <!-- 修改地址对话框 -->
    <Dialog
      v-model:visible="addressDialogVisible"
      modal
      header="修改收货地址"
      :style="{ width: '600px' }"
      class="address-dialog"
    >
      <div v-if="loadingAddresses" class="flex justify-center py-8">
        <ProgressSpinner size="large" />
      </div>
      
      <div v-else-if="addresses.length === 0" class="text-center py-8">
        <p class="text-gray-600 mb-4">您还没有收货地址</p>
        <Button
          label="添加地址"
          icon="pi pi-plus"
          @click="goToAddressManagement"
        />
      </div>
      
      <div v-else class="space-y-4">
        <div
          v-for="address in addresses"
          :key="address.id"
          class="border rounded-lg p-4 cursor-pointer transition-colors"
          :class="{
            'border-blue-500 bg-blue-50': selectedAddressId === address.id,
            'border-gray-200 hover:border-gray-300': selectedAddressId !== address.id
          }"
          @click="selectedAddressId = address.id"
        >
          <div class="flex items-start justify-between">
            <div class="flex-1">
              <div class="flex items-center mb-2">
                <span class="font-medium text-gray-900 mr-2">{{ address.recipient_name }}</span>
                <span class="text-gray-600">{{ address.phone }}</span>
                <Tag v-if="address.is_default" value="默认" severity="success" class="ml-2" />
              </div>
              <p class="text-gray-700">{{ address.full_address }}</p>
              <p v-if="address.postal_code" class="text-gray-600 text-sm mt-1">
                邮编：{{ address.postal_code }}
              </p>
            </div>
            <div class="ml-4">
              <i
                class="pi pi-check-circle text-xl"
                :class="{
                  'text-blue-500': selectedAddressId === address.id,
                  'text-gray-300': selectedAddressId !== address.id
                }"
              ></i>
            </div>
          </div>
        </div>
      </div>
      
      <template #footer>
        <div class="flex justify-between">
          <Button
            label="管理地址"
            icon="pi pi-cog"
            severity="secondary"
            outlined
            @click="goToAddressManagement"
          />
          <div class="space-x-3">
            <Button
              label="取消"
              severity="secondary"
              outlined
              @click="addressDialogVisible = false"
            />
            <Button
              label="确认修改"
              severity="primary"
              @click="updateOrderAddress"
              :disabled="!selectedAddressId"
              :loading="updatingAddress"
            />
          </div>
        </div>
      </template>
    </Dialog>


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
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../utils/api'
import addressService from '../services/addressService'
import Button from 'primevue/button'
import Card from 'primevue/card'
import Tag from 'primevue/tag'
import Dialog from 'primevue/dialog'
import ProgressSpinner from 'primevue/progressspinner'
import { useToast } from 'primevue/usetoast'
import afterSaleService from '@/services/afterSaleService'
import Dropdown from 'primevue/dropdown'
import Textarea from 'primevue/textarea'

const route = useRoute()
const router = useRouter()
const toast = useToast()

// 响应式数据
const order = ref(null)
const loading = ref(false)
const addressDialogVisible = ref(false)
const addresses = ref([])
const loadingAddresses = ref(false)
const selectedAddressId = ref(null)
const updatingAddress = ref(false)

// 获取订单详情
const fetchOrderDetail = async () => {
  try {
    loading.value = true
    const orderId = route.params.id
    const response = await api.get(`/orders/${orderId}`)
    order.value = response
  } catch (error) {
    console.error('获取订单详情失败:', error)
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: error.message || '获取订单详情失败，请重试',
      life: 3000
    })
  } finally {
    loading.value = false
  }
}

// 获取地址列表
const fetchAddresses = async () => {
  try {
    loadingAddresses.value = true
    const response = await addressService.getAddresses()
    addresses.value = response
    // 默认选择当前订单的地址
    if (order.value?.address_id) {
      selectedAddressId.value = order.value.address_id
    }
  } catch (error) {
    console.error('获取地址列表失败:', error)
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: '获取地址列表失败，请重试',
      life: 3000
    })
  } finally {
    loadingAddresses.value = false
  }
}

// 显示地址选择对话框
const showAddressDialog = async () => {
  addressDialogVisible.value = true
  await fetchAddresses()
}

// 更新订单地址
const updateOrderAddress = async () => {
  if (!selectedAddressId.value) {
    toast.add({
      severity: 'warn',
      summary: '提示',
      detail: '请选择一个收货地址',
      life: 3000
    })
    return
  }

  try {
    updatingAddress.value = true
    await api.put(`/orders/${order.value.id}/update-address`, {
      address_id: selectedAddressId.value
    })
    
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '收货地址修改成功',
      life: 3000
    })
    
    addressDialogVisible.value = false
    await fetchOrderDetail() // 重新获取订单详情
  } catch (error) {
    console.error('修改地址失败:', error)
    toast.add({
      severity: 'error',
      summary: '修改失败',
      detail: error.message || '修改地址失败，请重试',
      life: 3000
    })
  } finally {
    updatingAddress.value = false
  }
}

// 跳转到地址管理页面
const goToAddressManagement = () => {
  addressDialogVisible.value = false
  router.push('/address')
}

// 支付订单
const payOrder = async () => {
  try {
    await api.post(`/orders/${order.value.id}/pay`)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '支付成功',
      life: 3000
    })
    fetchOrderDetail() // 重新获取订单详情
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
const cancelOrder = async () => {
  try {
    await api.post(`/orders/${order.value.id}/cancel`)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '订单已取消',
      life: 3000
    })
    fetchOrderDetail() // 重新获取订单详情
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
const confirmReceipt = async () => {
  try {
    await api.post(`/orders/${order.value.id}/confirm`)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '确认收货成功',
      life: 3000
    })
    fetchOrderDetail() // 重新获取订单详情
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
const buyAgain = async () => {
  try {
    await api.post(`/orders/${order.value.id}/buy-again`)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '商品已添加到购物车',
      life: 3000
    })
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


// 格式化日期
const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

// 获取状态标签
const getStatusLabel = (status) => {
  const statusMap = {
    pending: '待支付',
    paid: '已支付',
    shipped: '已发货',
    completed: '已完成',
    cancelled: '已取消'
  }
  return statusMap[status] || status
}

// 获取状态颜色
const getStatusSeverity = (status) => {
  const severityMap = {
    pending: 'warning',
    paid: 'info',
    shipped: 'primary',
    completed: 'success',
    cancelled: 'danger'
  }
  return severityMap[status] || 'secondary'
}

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

// 申请售后
const applyAfterSale = () => {
  afterSaleForm.value.order_id = order.value.id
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

// 组件挂载时获取订单详情
onMounted(() => {
  fetchOrderDetail()
})
</script>

<style scoped>
/* 自定义样式 */
.p-card {
  border: 1px solid #e5e7eb;
}

.p-card:hover {
  border-color: #d1d5db;
}

.min-w-32 {
  min-width: 8rem;
}

.p-tag {
  font-weight: 500;
}

.address-dialog .p-dialog-content {
  padding: 1.5rem;
}

.address-dialog .p-dialog-footer {
  padding: 1rem 1.5rem;
  border-top: 1px solid #e5e7eb;
}
</style>




