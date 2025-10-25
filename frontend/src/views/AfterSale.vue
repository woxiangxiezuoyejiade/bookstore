<template>
  <div class="min-h-screen bg-gray-50 p-6">
    <div class="max-w-6xl mx-auto">
      <!-- 页面标题 -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900 mb-2">售后服务</h1>
        <p class="text-gray-600">管理您的退换货申请</p>
      </div>

      <!-- 售后申请列表 -->
      <div class="space-y-6">
        <!-- 加载状态 -->
        <div v-if="loading" class="flex justify-center py-12">
          <ProgressSpinner size="large" />
        </div>

        <!-- 空状态 -->
        <div v-else-if="afterSales.length === 0" class="text-center py-12">
          <div class="mb-4">
            <i class="pi pi-shield text-6xl text-gray-300"></i>
          </div>
          <h3 class="text-xl font-semibold text-gray-900 mb-2">暂无售后申请</h3>
          <p class="text-gray-600 mb-6">您还没有任何售后申请记录</p>
          <Button label="查看订单" icon="pi pi-shopping-bag" @click="$router.push('/orders')" />
        </div>

        <!-- 售后申请卡片 -->
        <div v-else>
          <Card v-for="afterSale in afterSales" :key="afterSale.id" class="mb-6 shadow-sm">
            <template #header>
              <div class="p-6 pb-0">
                <div class="flex justify-between items-start mb-4">
                  <div>
                    <h3 class="text-lg font-semibold text-gray-900 mb-1">
                      售后申请 #{{ afterSale.id }}
                    </h3>
                    <p class="text-sm text-gray-600">
                      订单号：{{ afterSale.order_number }}
                    </p>
                    <p class="text-sm text-gray-600">
                      申请时间：{{ formatDate(afterSale.created_at) }}
                    </p>
                  </div>
                  <Tag
                    :value="getStatusLabel(afterSale.status)"
                    :severity="getStatusSeverity(afterSale.status)"
                    class="text-sm"
                  />
                </div>
              </div>
            </template>

            <template #content>
              <div class="px-6">
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                  <div>
                    <h5 class="font-medium text-gray-900 mb-2">售后类型</h5>
                    <p class="text-gray-700">{{ getTypeLabel(afterSale.type) }}</p>
                  </div>
                  <div v-if="afterSale.refund_amount">
                    <h5 class="font-medium text-gray-900 mb-2">退款金额</h5>
                    <p class="text-lg font-semibold text-red-600">¥{{ afterSale.refund_amount.toFixed(2) }}</p>
                  </div>
                </div>
                
                <div class="mb-6">
                  <h5 class="font-medium text-gray-900 mb-2">申请原因</h5>
                  <p class="text-gray-700 bg-gray-50 p-4 rounded-lg">{{ afterSale.reason }}</p>
                </div>
                
                <div v-if="afterSale.admin_note" class="mb-6">
                  <h5 class="font-medium text-gray-900 mb-2">处理备注</h5>
                  <p class="text-gray-700 bg-blue-50 p-4 rounded-lg">{{ afterSale.admin_note }}</p>
                </div>
              </div>
            </template>

            <template #footer>
              <div class="px-6 pb-6">
                <div class="flex justify-end space-x-3">
                  <Button
                    label="查看订单"
                    icon="pi pi-eye"
                    severity="secondary"
                    outlined
                    size="small"
                    @click="viewOrder(afterSale.order_id)"
                  />
                </div>
              </div>
            </template>
          </Card>
        </div>
      </div>
    </div>

    <!-- 申请售后对话框 -->
    <Dialog 
      v-model:visible="showApplyDialog" 
      modal 
      header="申请售后" 
      :style="{ width: '600px' }"
    >
      <div class="space-y-6">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">售后类型</label>
          <Dropdown
            v-model="applyForm.type"
            :options="typeOptions"
            optionLabel="label"
            optionValue="value"
            placeholder="请选择售后类型"
            class="w-full"
          />
        </div>
        
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">申请原因</label>
          <Textarea
            v-model="applyForm.reason"
            placeholder="请详细描述售后原因"
            rows="4"
            class="w-full"
          />
        </div>
      </div>
      
      <template #footer>
        <Button label="取消" severity="secondary" @click="showApplyDialog = false; resetApplyForm()" />
        <Button label="提交申请" @click="submitAfterSale" :loading="submitting" />
      </template>
    </Dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import afterSaleService from '../services/afterSaleService'
import Button from 'primevue/button'
import Card from 'primevue/card'
import Tag from 'primevue/tag'
import Dialog from 'primevue/dialog'
import Dropdown from 'primevue/dropdown'
import Textarea from 'primevue/textarea'
import ProgressSpinner from 'primevue/progressspinner'
import { useToast } from 'primevue/usetoast'

const router = useRouter()
const toast = useToast()

// 响应式数据
const afterSales = ref([])
const loading = ref(false)
const showApplyDialog = ref(false)
const submitting = ref(false)

const applyForm = ref({
  order_id: null,
  type: '',
  reason: ''
})

const typeOptions = [
  { label: '退货退款', value: 'refund' },
  { label: '换货', value: 'exchange' },
  { label: '仅退款', value: 'refund_only' }
]

// 获取售后申请列表
const fetchAfterSales = async () => {
  try {
    loading.value = true
    const response = await afterSaleService.getMyAfterSales()
    afterSales.value = response
  } catch (error) {
    console.error('获取售后申请失败:', error)
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: '获取售后申请失败',
      life: 3000
    })
  } finally {
    loading.value = false
  }
}

// 提交售后申请
const submitAfterSale = async () => {
  if (!applyForm.value.type || !applyForm.value.reason) {
    toast.add({
      severity: 'warn',
      summary: '提示',
      detail: '请填写完整的售后信息',
      life: 3000
    })
    return
  }

  try {
    submitting.value = true
    await afterSaleService.applyAfterSale(applyForm.value)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '售后申请提交成功',
      life: 3000
    })
    showApplyDialog.value = false
    resetApplyForm()
    fetchAfterSales()
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '申请失败',
      detail: error.message || '提交售后申请失败',
      life: 3000
    })
  } finally {
    submitting.value = false
  }
}

// 重置申请表单
const resetApplyForm = () => {
  applyForm.value = {
    order_id: null,
    type: '',
    reason: ''
  }
}

// 查看订单
const viewOrder = (orderId) => {
  router.push(`/order/${orderId}`)
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// 获取状态标签
const getStatusLabel = (status) => {
  const statusMap = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已拒绝',
    completed: '已完成'
  }
  return statusMap[status] || status
}

// 获取状态颜色
const getStatusSeverity = (status) => {
  const severityMap = {
    pending: 'warning',
    approved: 'info',
    rejected: 'danger',
    completed: 'success'
  }
  return severityMap[status] || 'secondary'
}

// 获取类型标签
const getTypeLabel = (type) => {
  const typeMap = {
    refund: '退货退款',
    exchange: '换货',
    refund_only: '仅退款'
  }
  return typeMap[type] || type
}

// 暴露申请售后方法给外部调用
const applyAfterSale = (orderId) => {
  applyForm.value.order_id = orderId
  showApplyDialog.value = true
}

defineExpose({
  applyAfterSale
})

onMounted(() => {
  fetchAfterSales()
})
</script>

<style scoped>
.p-card {
  border: 1px solid #e5e7eb;
}

.p-card:hover {
  border-color: #d1d5db;
}
</style>

