<template>
  <div class="promotion-manager">
    <div class="promotion-header">
      <h3>促销管理</h3>
      <Button 
        label="添加促销" 
        icon="pi pi-plus" 
        @click="showAddPromotion"
        class="p-button-success"
      />
    </div>
    
    <!-- 促销列表 -->
    <DataTable 
      :value="promotions" 
      :loading="loading"
      class="promotions-table"
      :paginator="true"
      :rows="10"
      :first="0"
      :totalRecords="promotions.length"
    >
      <Column field="name" header="促销名称">
        <template #body="slotProps">
          {{ slotProps.data.promotion.name }}
        </template>
      </Column>
      <Column field="type" header="类型">
        <template #body="slotProps">
          <Tag :value="getPromotionTypeLabel(slotProps.data.promotion.type)" />
        </template>
      </Column>
      <Column field="original_price" header="原价">
        <template #body="slotProps">
          ¥{{ props.book.price }}
        </template>
      </Column>
      <Column field="promotion_price" header="折扣价">
        <template #body="slotProps">
          {{ formatPromotionPrice(slotProps.data) }}
        </template>
      </Column>
      <Column field="start_time" header="开始时间">
        <template #body="slotProps">
          {{ formatDate(slotProps.data.start_time) }}
        </template>
      </Column>
      <Column field="end_time" header="结束时间">
        <template #body="slotProps">
          {{ formatDate(slotProps.data.end_time) }}
        </template>
      </Column>
      <Column header="操作">
        <template #body="slotProps">
          <div class="flex gap-2">
            <Button 
              icon="pi pi-pencil" 
              class="p-button-info p-button-sm" 
              @click="editPromotion(slotProps.data)"
              :disabled="!slotProps.data.is_active"
              v-tooltip="'编辑促销'"
            />
            <Button 
              icon="pi pi-times" 
              class="p-button-danger p-button-sm" 
              @click="deactivatePromotion(slotProps.data)"
              :disabled="!slotProps.data.is_active"
              v-tooltip="'停用促销'"
            />
          </div>
        </template>
      </Column>
    </DataTable>
    
    <!-- 促销编辑对话框 -->
    <Dialog 
      v-model:visible="promotionFormVisible" 
      :header="isEditing ? '编辑促销' : '添加促销'"
      :style="{width: '450px'}"
      :modal="true"
    >
      <div class="promotion-form">
        <div class="field">
          <label for="name">促销名称</label>
          <InputText 
            id="name" 
            v-model="promotionForm.name" 
            class="w-full"
          />
        </div>
        
        <div class="field">
          <label for="type">促销类型</label>
          <Select 
            id="type"
            v-model="promotionForm.type" 
            :options="promotionTypes"
            optionLabel="label"
            optionValue="value"
            class="w-full"
            @change="onPromotionTypeChange"
          />
        </div>
        
        <div class="field">
          <label for="value">{{ getValueLabel() }}</label>
          <InputNumber 
            id="value"
            v-model="promotionForm.value" 
            :min="0"
            :max="getMaxValue()"
            :step="promotionForm.type === 'discount' ? 0.01 : 1"
            :minFractionDigits="promotionForm.type === 'discount' ? 2 : 0"
            :maxFractionDigits="promotionForm.type === 'discount' ? 2 : 0"
            :suffix="getValueSuffix()"
            class="w-full"
          />
        </div>
        
        <div class="field">
          <label for="start_time">开始时间</label>
          <DatePicker 
            id="start_time"
            v-model="promotionForm.start_time" 
            showTime
            class="w-full"
          />
        </div>
        
        <div class="field">
          <label for="end_time">结束时间</label>
          <DatePicker 
            id="end_time"
            v-model="promotionForm.end_time" 
            showTime
            class="w-full"
          />
        </div>
      </div>
      
      <template #footer>
        <Button 
          label="取消" 
          icon="pi pi-times" 
          @click="promotionFormVisible = false"
          class="p-button-text"
        />
        <Button 
          label="保存" 
          icon="pi pi-check" 
          @click="savePromotion"
          :loading="saving"
        />
      </template>
    </Dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useToast } from 'primevue/usetoast'
import DataTable from 'primevue/datatable'
import Column from 'primevue/column'
import Button from 'primevue/button'
import Dialog from 'primevue/dialog'
import InputText from 'primevue/inputtext'
import InputNumber from 'primevue/inputnumber'
import Select from 'primevue/select'
import DatePicker from 'primevue/datepicker'
import Tag from 'primevue/tag'
import { promotionService } from '@/services/promotionService'

const props = defineProps({
  book: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['close', 'updated'])

const toast = useToast()

// 响应式数据
const promotions = ref([])
const loading = ref(false)
const promotionFormVisible = ref(false)
const isEditing = ref(false)
const editingPromotionId = ref(null)
const saving = ref(false)

const promotionForm = ref({
  name: '',
  type: 'discount',
  value: 0,
  start_time: new Date(),
  end_time: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000) // 默认7天后
})

const promotionTypes = ref([
  { label: '折扣优惠', value: 'discount' },
  { label: '特价销售', value: 'special_price' }
])

const getValueLabel = () => {
  switch (promotionForm.value.type) {
    case 'discount':
      return '折扣率（如0.8表示8折）'
    case 'special_price':
      return '特价金额'
    default:
      return '值'
  }
}

const getMaxValue = () => {
  switch (promotionForm.value.type) {
    case 'discount':
      return 1  // 最大1.0（原价）
    case 'special_price':
      return 9999
    default:
      return 100
  }
}

const getValueSuffix = () => {
  switch (promotionForm.value.type) {
    case 'discount':
      return ''
    case 'special_price':
      return '元'
    default:
      return ''
  }
}

const getPromotionTypeLabel = (type) => {
  const typeMap = {
    'discount': '折扣优惠',
    'special_price': '特价销售'
  }
  return typeMap[type] || type
}

const getPromotionStatus = (promotion) => {
  const now = new Date()
  const startTime = new Date(promotion.start_time)
  const endTime = new Date(promotion.end_time)
  
  if (!promotion.is_active) {
    return '已停用'
  } else if (now < startTime) {
    return '未开始'
  } else if (now > endTime) {
    return '已过期'
  } else {
    return '活跃'
  }
}

const getPromotionStatusSeverity = (promotion) => {
  const now = new Date()
  const startTime = new Date(promotion.start_time)
  const endTime = new Date(promotion.end_time)
  
  if (!promotion.is_active) {
    return 'secondary'
  } else if (now < startTime) {
    return 'info'
  } else if (now > endTime) {
    return 'danger'
  } else {
    return 'success'
  }
}

const formatPromotionValue = (promotion) => {
  const promotionType = promotion.promotion ? promotion.promotion.type : promotion.type
  const promotionValue = promotion.promotion ? promotion.promotion.value : promotion.value
  
  switch (promotionType) {
    case 'discount':
      return `${(promotionValue * 10).toFixed(1)}折`
    case 'special_price':
      return `¥${promotionValue}`
    default:
      return promotionValue
  }
}

const formatPromotionPrice = (promotion) => {
  const promotionType = promotion.promotion ? promotion.promotion.type : promotion.type
  const promotionValue = parseFloat(promotion.promotion ? promotion.promotion.value : promotion.value)
  const originalPrice = parseFloat(props.book.price)
  
  switch (promotionType) {
    case 'discount':
      return `¥${(originalPrice * promotionValue).toFixed(2)}`
    case 'special_price':
      return `¥${promotionValue.toFixed(2)}`
    default:
      return `¥${originalPrice.toFixed(2)}`
  }
}

const formatDate = (dateString) => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleString('zh-CN')
}

// 方法定义
const resetForm = () => {
  promotionForm.value = {
    name: '',
    type: 'discount',
    value: 0,
    start_time: new Date(),
    end_time: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000)
  }
  isEditing.value = false
  editingPromotionId.value = null
}

const showAddPromotion = () => {
  resetForm()
  promotionFormVisible.value = true
}

const editPromotion = (promotion) => {
  // 设置编辑模式
  isEditing.value = true
  editingPromotionId.value = promotion.id
  
  // 填充表单数据
  promotionForm.value = {
    name: promotion.promotion.name,
    type: promotion.promotion.type,
    value: parseFloat(promotion.promotion.value),
    start_time: new Date(promotion.start_time),
    end_time: new Date(promotion.end_time)
  }
  
  promotionFormVisible.value = true
}

const deactivatePromotion = async (promotion) => {
  try {
    await promotionService.deactivateBookPromotion(props.book.id, promotion.id)
    toast.add({
      severity: 'success',
      summary: '停用成功',
      detail: '促销已停用',
      life: 3000
    })
    await loadPromotions()
    emit('updated')
  } catch (error) {
    console.error('停用促销失败:', error)
    toast.add({
      severity: 'error',
      summary: '停用失败',
      detail: error.response?.data?.message || error.message || '停用失败，请重试',
      life: 3000
    })
  }
}

const savePromotion = async () => {
  saving.value = true
  try {
    const bookPromotionData = {
      name: promotionForm.value.name,
      type: promotionForm.value.type,
      value: promotionForm.value.value.toString(),
      description: '',
      start_time: promotionForm.value.start_time.toISOString(),
      end_time: promotionForm.value.end_time.toISOString()
    }
    
    if (isEditing.value && editingPromotionId.value) {
      // 编辑模式：更新现有促销
      await promotionService.updateBookPromotion(props.book.id, editingPromotionId.value, bookPromotionData)
    } else {
      // 新增模式：创建新促销
      await promotionService.createBookPromotion(props.book.id, bookPromotionData)
    }
    
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: isEditing.value ? '促销已更新' : '促销已创建',
      life: 3000
    })
    
    promotionFormVisible.value = false
    await loadPromotions()
    emit('updated')
  } catch (error) {
    console.error('保存促销失败:', error)
    toast.add({
      severity: 'error',
      summary: '保存失败',
      detail: error.response?.data?.message || error.message || '保存失败，请重试',
      life: 3000
    })
  } finally {
    saving.value = false
  }
}

const onPromotionTypeChange = () => {
  // 当促销类型改变时，重置值
  promotionForm.value.value = 0
}

const loadPromotions = async () => {
  loading.value = true
  try {
    const response = await promotionService.getBookPromotions(props.book.id)
    console.log(response)
    promotions.value = response
    console.log(promotions.value.name)
  } catch (error) {
    console.error('加载促销列表失败:', error)
    toast.add({
      severity: 'error',
      summary: '加载失败',
      detail: error.response?.data?.message || error.message || '无法加载促销列表',
      life: 3000
    })
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadPromotions()
})
</script>

<style scoped>
.promotion-manager {
  padding: 1rem;
}

.promotion-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.promotion-header h3 {
  margin: 0;
  color: #2c3e50;
}

.promotions-table {
  margin-bottom: 1rem;
}

.promotion-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.field label {
  font-weight: 600;
  color: #495057;
}

.w-full {
  width: 100%;
}
</style>