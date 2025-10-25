<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useToast } from 'primevue/usetoast'
import addressService from '../services/addressService'

// 导入PrimeVue组件
import Button from 'primevue/button'
import Dialog from 'primevue/dialog'
import InputText from 'primevue/inputtext'
import Textarea from 'primevue/textarea'
import Checkbox from 'primevue/checkbox'
import ProgressSpinner from 'primevue/progressspinner'
import Card from 'primevue/card'
import Divider from 'primevue/divider'

const router = useRouter()
const userStore = useUserStore()
const toast = useToast()

// 确保数组正确初始化
const addresses = ref([])
const loading = ref(false)
const showAddDialog = ref(false)
const showEditDialog = ref(false)
const editingAddress = ref(null)

const addressForm = ref({
  recipient_name: '',
  phone: '',
  province: '',
  city: '',
  district: '',
  detailed_address: '',
  postal_code: '',
  is_default: false
})

// 重置表单
const resetForm = () => {
  addressForm.value = {
    recipient_name: '',
    phone: '',
    province: '',
    city: '',
    district: '',
    detailed_address: '',
    postal_code: '',
    is_default: false
  }
}

// 获取地址列表
const fetchAddresses = async () => {
  try {
    loading.value = true
    const response = await addressService.getAddresses()
    console.log('获取地址列表响应:', response)
    console.log('获取地址列表响应数据:', response.data)
    // 确保响应数据是数组
    addresses.value = Array.isArray(response) ? response : []
  } catch (error) {
    console.error('获取地址列表失败:', error)
    addresses.value = [] // 确保在错误情况下也是数组
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: '获取地址列表失败',
      life: 3000
    })
  } finally {
    loading.value = false
  }
}

// 添加地址
const addAddress = async () => {
  try {
    await addressService.addAddress(addressForm.value)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '地址添加成功',
      life: 3000
    })
    showAddDialog.value = false
    resetForm()
    fetchAddresses()
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: error.response?.data?.message || '添加地址失败',
      life: 3000
    })
  }
}

// 编辑地址
const editAddress = (address) => {
  editingAddress.value = address
  addressForm.value = { ...address }
  showEditDialog.value = true
}

// 更新地址
const updateAddress = async () => {
  try {
    await addressService.updateAddress(editingAddress.value.id, addressForm.value)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '地址更新成功',
      life: 3000
    })
    showEditDialog.value = false
    resetForm()
    fetchAddresses()
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: error.response?.data?.message || '更新地址失败',
      life: 3000
    })
  }
}

// 删除地址
const deleteAddress = async (addressId) => {
  try {
    await addressService.deleteAddress(addressId)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '地址删除成功',
      life: 3000
    })
    fetchAddresses()
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: '删除地址失败',
      life: 3000
    })
  }
}

// 设置默认地址
const setDefaultAddress = async (addressId) => {
  try {
    await addressService.setDefaultAddress(addressId)
    toast.add({
      severity: 'success',
      summary: '成功',
      detail: '默认地址设置成功',
      life: 3000
    })
    fetchAddresses()
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: '设置默认地址失败',
      life: 3000
    })
  }
}

// 确认删除
const confirmDelete = (addressId) => {
  if (confirm('确定要删除这个地址吗？')) {
    deleteAddress(addressId)
  }
}

onMounted(() => {
  if (!userStore.isAuthenticated) {
    router.push({ name: 'auth' })
    return
  }
  fetchAddresses()
})
</script>

<template>
  <div class="address-container">
    <div class="page-header">
      <h1 class="page-title">地址管理</h1>
      <Button 
        label="添加新地址" 
        icon="pi pi-plus" 
        @click="showAddDialog = true"
        :disabled="addresses.length >= 5"
      />
    </div>

    <div v-if="loading" class="loading-container">
      <ProgressSpinner />
    </div>

    <div v-else-if="addresses.length === 0" class="empty-state">
      <div class="empty-content">
        <i class="pi pi-map-marker empty-icon"></i>
        <h3>暂无地址</h3>
        <p>请添加您的收货地址</p>
        <Button 
          label="添加地址" 
          icon="pi pi-plus" 
          @click="showAddDialog = true"
        />
      </div>
    </div>

    <div v-else class="address-list">
      <Card v-for="address in addresses" :key="address.id" class="address-card">
        <template #content>
          <div class="address-content">
            <div class="address-info">
              <div class="address-header">
                <h4 class="recipient-name">{{ address.recipient_name }}</h4>
                <span class="phone">{{ address.phone }}</span>
                <Tag v-if="address.is_default" value="默认" severity="success" class="default-tag" />
              </div>
              <p class="address-text">{{ address.full_address }}</p>
              <p v-if="address.postal_code" class="postal-code">邮编：{{ address.postal_code }}</p>
            </div>
            <div class="address-actions">
              <Button 
                label="编辑" 
                icon="pi pi-pencil" 
                size="small" 
                severity="secondary"
                @click="editAddress(address)"
              />
              <Button 
                v-if="!address.is_default"
                label="设为默认" 
                icon="pi pi-star" 
                size="small" 
                severity="info"
                @click="setDefaultAddress(address.id)"
              />
              <Button 
                label="删除" 
                icon="pi pi-trash" 
                size="small" 
                severity="danger"
                @click="confirmDelete(address.id)"
              />
            </div>
          </div>
        </template>
      </Card>
    </div>

    <!-- 添加地址对话框 -->
    <Dialog 
      v-model:visible="showAddDialog" 
      modal 
      header="添加新地址" 
      :style="{ width: '500px' }"
    >
      <div class="address-form">
        <div class="form-row">
          <div class="form-field">
            <label>收件人姓名 *</label>
            <InputText v-model="addressForm.recipient_name" placeholder="请输入收件人姓名" />
          </div>
          <div class="form-field">
            <label>手机号 *</label>
            <InputText v-model="addressForm.phone" placeholder="请输入手机号" />
          </div>
        </div>
        <div class="form-row">
          <div class="form-field">
            <label>省份 *</label>
            <InputText v-model="addressForm.province" placeholder="请输入省份" />
          </div>
          <div class="form-field">
            <label>城市 *</label>
            <InputText v-model="addressForm.city" placeholder="请输入城市" />
          </div>
          <div class="form-field">
            <label>区县 *</label>
            <InputText v-model="addressForm.district" placeholder="请输入区县" />
          </div>
        </div>
        <div class="form-field">
          <label>详细地址 *</label>
          <Textarea v-model="addressForm.detailed_address" placeholder="请输入详细地址" rows="3" />
        </div>
        <div class="form-field">
          <label>邮政编码</label>
          <InputText v-model="addressForm.postal_code" placeholder="请输入邮政编码" />
        </div>
        <div class="form-field">
          <Checkbox v-model="addressForm.is_default" :binary="true" />
          <label class="checkbox-label">设为默认地址</label>
        </div>
      </div>
      <template #footer>
        <Button label="取消" severity="secondary" @click="showAddDialog = false; resetForm()" />
        <Button label="保存" @click="addAddress" />
      </template>
    </Dialog>

    <!-- 编辑地址对话框 -->
    <Dialog 
      v-model:visible="showEditDialog" 
      modal 
      header="编辑地址" 
      :style="{ width: '500px' }"
    >
      <div class="address-form">
        <div class="form-row">
          <div class="form-field">
            <label>收件人姓名 *</label>
            <InputText v-model="addressForm.recipient_name" placeholder="请输入收件人姓名" />
          </div>
          <div class="form-field">
            <label>手机号 *</label>
            <InputText v-model="addressForm.phone" placeholder="请输入手机号" />
          </div>
        </div>
        <div class="form-row">
          <div class="form-field">
            <label>省份 *</label>
            <InputText v-model="addressForm.province" placeholder="请输入省份" />
          </div>
          <div class="form-field">
            <label>城市 *</label>
            <InputText v-model="addressForm.city" placeholder="请输入城市" />
          </div>
          <div class="form-field">
            <label>区县 *</label>
            <InputText v-model="addressForm.district" placeholder="请输入区县" />
          </div>
        </div>
        <div class="form-field">
          <label>详细地址 *</label>
          <Textarea v-model="addressForm.detailed_address" placeholder="请输入详细地址" rows="3" />
        </div>
        <div class="form-field">
          <label>邮政编码</label>
          <InputText v-model="addressForm.postal_code" placeholder="请输入邮政编码" />
        </div>
        <div class="form-field">
          <Checkbox v-model="addressForm.is_default" :binary="true" />
          <label class="checkbox-label">设为默认地址</label>
        </div>
      </div>
      <template #footer>
        <Button label="取消" severity="secondary" @click="showEditDialog = false; resetForm()" />
        <Button label="保存" @click="updateAddress" />
      </template>
    </Dialog>
  </div>
</template>

<style scoped>
.address-container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #e0e0e0;
}

.page-title {
  font-size: 2rem;
  font-weight: bold;
  color: #333;
  margin: 0;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 400px;
}

.empty-content {
  text-align: center;
}

.empty-icon {
  font-size: 4rem;
  color: #ccc;
  margin-bottom: 20px;
}

.address-list {
  display: grid;
  gap: 20px;
}

.address-card {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
}

.address-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.address-info {
  flex: 1;
}

.address-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 10px;
}

.recipient-name {
  font-size: 1.1rem;
  font-weight: bold;
  margin: 0;
}

.phone {
  color: #666;
}

.default-tag {
  font-size: 0.8rem;
}

.address-text {
  color: #333;
  margin: 5px 0;
  line-height: 1.5;
}

.postal-code {
  color: #666;
  font-size: 0.9rem;
  margin: 5px 0 0 0;
}

.address-actions {
  display: flex;
  gap: 10px;
  flex-direction: column;
}

.address-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.form-field label {
  font-weight: 500;
  color: #333;
}

.checkbox-label {
  margin-left: 8px;
  cursor: pointer;
}

@media (max-width: 768px) {
  .address-content {
    flex-direction: column;
    gap: 15px;
  }
  
  .address-actions {
    flex-direction: row;
    justify-content: flex-start;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
}
</style>