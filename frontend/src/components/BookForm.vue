<template>
  <div class="book-form">
    <form @submit.prevent="handleSubmit">
      <!-- 基本信息 -->
      <div class="form-section">
        <h3 class="section-title">📖 基本信息</h3>
        
        <div class="form-grid">
          <!-- 书名 -->
          <div class="form-field">
            <label for="title" class="field-label">书名 *</label>
            <InputText 
              id="title"
              v-model="formData.title" 
              :class="{ 'p-invalid': errors.title }"
              placeholder="请输入书名"
              class="w-full"
            />
            <small v-if="errors.title" class="p-error">{{ errors.title }}</small>
          </div>
          
          <!-- 作者 -->
          <div class="form-field">
            <label for="author" class="field-label">作者 *</label>
            <InputText 
              id="author"
              v-model="formData.author" 
              :class="{ 'p-invalid': errors.author }"
              placeholder="请输入作者姓名"
              class="w-full"
            />
            <small v-if="errors.author" class="p-error">{{ errors.author }}</small>
          </div>
          
          <!-- 分类 -->
          <div class="form-field">
            <label for="category" class="field-label">分类 *</label>
            <Dropdown 
              id="category"
              v-model="formData.category" 
              :options="bookCategories" 
              optionLabel="label" 
              optionValue="value"
              placeholder="选择分类"
              :class="{ 'p-invalid': errors.category }"
              class="w-full"
            />
            <small v-if="errors.category" class="p-error">{{ errors.category }}</small>
          </div>
          
          <!-- 价格 -->
          <div class="form-field">
            <label for="price" class="field-label">价格 *</label>
            <InputNumber 
              id="price"
              v-model="formData.price" 
              mode="currency" 
              currency="CNY" 
              locale="zh-CN"
              :minFractionDigits="2"
              :class="{ 'p-invalid': errors.price }"
              placeholder="0.00"
              class="w-full"
            />
            <small v-if="errors.price" class="p-error">{{ errors.price }}</small>
          </div>
          
          <!-- 库存 -->
          <div class="form-field">
            <label for="stock" class="field-label">库存 *</label>
            <InputNumber 
              id="stock"
              v-model="formData.stock" 
              :min="0"
              :class="{ 'p-invalid': errors.stock }"
              placeholder="0"
              class="w-full"
            />
            <small v-if="errors.stock" class="p-error">{{ errors.stock }}</small>
          </div>
        </div>
      </div>
      
      <!-- 描述 -->
      <div class="form-section">
        <h3 class="section-title">📝 详细描述</h3>
        <div class="form-field">
          <label for="description" class="field-label">书籍描述</label>
          <Textarea 
            id="description"
            v-model="formData.description" 
            rows="4" 
            placeholder="请输入书籍描述..."
            class="w-full"
          />
        </div>
      </div>
      
      <!-- 多图片上传 -->
      <div class="form-section">
        <h3 class="section-title">🖼️ 书籍图片</h3>
        
        <div class="image-upload-section">
          <!-- 已上传图片预览 -->
          <div v-if="imageList.length > 0" class="image-gallery">
            <div class="gallery-header">
              <span class="gallery-title">已上传图片 ({{ imageList.length }})</span>
              <small class="gallery-hint">第一张图片将作为封面在首页展示</small>
            </div>
            <div class="image-grid">
              <div 
                v-for="(image, index) in imageList" 
                :key="index" 
                class="image-item"
                :class="{ 'is-cover': index === 0 }"
              >
                <img :src="image.url" :alt="`图片 ${index + 1}`" class="preview-image" />
                <div class="image-overlay">
                  <div class="image-actions">
                    <Button 
                      v-if="index !== 0"
                      icon="pi pi-arrow-up" 
                      class="p-button-rounded p-button-sm p-button-info"
                      @click="moveImageUp(index)"
                      v-tooltip.top="'设为封面'"
                    />
                    <Button 
                      icon="pi pi-times" 
                      class="p-button-rounded p-button-sm p-button-danger"
                      @click="removeImage(index)"
                      v-tooltip.top="'删除图片'"
                    />
                  </div>
                  <div v-if="index === 0" class="cover-badge">
                    <i class="pi pi-star"></i>
                    <span>封面</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 图片上传区域 -->
          <div class="upload-area">
            <FileUpload 
              ref="fileUpload"
              mode="basic" 
              name="images"
              accept="image/*" 
              :maxFileSize="5000000"
              :auto="false"
              :multiple="true"
              chooseLabel="选择图片"
              @select="onFileSelect"
              class="upload-component"
            />
            
            <div class="upload-hint">
              <i class="pi pi-cloud-upload upload-icon"></i>
              <p>支持 JPG、PNG、GIF 格式，最大 5MB，可选择多张图片</p>
              <p class="upload-note">第一张图片将作为封面在首页展示</p>
            </div>
          </div>
          
          <!-- 或者输入图片URL -->
          <div class="url-input-section">
            <label class="field-label">或输入图片URL</label>
            <div class="url-input-group">
              <InputText 
                v-model="imageUrl" 
                placeholder="https://example.com/image.jpg"
                class="url-input"
              />
              <Button 
                label="添加" 
                icon="pi pi-plus" 
                @click="addImageUrl"
                :disabled="!imageUrl"
                class="p-button-outlined"
              />
            </div>
          </div>
        </div>
      </div>

      
      <!-- 操作按钮 -->
      <div class="form-actions">
        <Button 
          label="取消" 
          icon="pi pi-times" 
          @click="$emit('cancel')"
          class="p-button-secondary"
        />
        <Button 
          type="submit"
          :label="isEditing ? '更新书籍' : '添加书籍'" 
          :icon="isEditing ? 'pi pi-check' : 'pi pi-plus'"
          :loading="loading"
          class="p-button-primary"
        />
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { useToast } from 'primevue/usetoast'
import InputText from 'primevue/inputtext'
import InputNumber from 'primevue/inputnumber'
import Dropdown from 'primevue/dropdown'
import Textarea from 'primevue/textarea'
import Button from 'primevue/button'
import FileUpload from 'primevue/fileupload'
import RadioButton from 'primevue/radiobutton'

// Props
const props = defineProps({
  book: {
    type: Object,
    default: null
  }
})

// Emits
const emit = defineEmits(['save', 'cancel'])

// 组合式API
const toast = useToast()

// 书籍分类选项
const bookCategories = [
  { label: '小说', value: 'FICTION' },
  { label: '科幻', value: 'SCIENCE_FICTION' },
  { label: '奇幻', value: 'FANTASY' },
  { label: '悬疑', value: 'MYSTERY' },
  { label: '传记', value: 'BIOGRAPHY' },
  { label: '历史', value: 'HISTORY' },
  { label: '科技', value: 'TECHNOLOGY' },
  { label: '哲学', value: 'PHILOSOPHY' }
]

// 响应式数据 - 将所有 ref 声明放在前面
const loading = ref(false)
const imageUrl = ref('')
const imageList = ref([])
const fileUpload = ref(null)
const selectedFiles = ref([])  // 移到前面声明

// 表单数据
const formData = reactive({
  title: '',
  author: '',
  description: '',
  price: null,
  stock: null,
  category: '',

})

// 错误信息
const errors = reactive({
  title: '',
  author: '',
  price: '',
  stock: '',
  category: ''
})

// 重置表单 - 现在可以安全使用 selectedFiles
const resetForm = () => {
  Object.assign(formData, {
    title: '',
    author: '',
    description: '',
    price: null,
    stock: null,
    category: '',
  })
  Object.assign(errors, {
    title: '',
    author: '',
    price: '',
    stock: '',
    category: ''
  })
  imageList.value = []
  selectedFiles.value = []  // 现在可以安全访问
  imageUrl.value = ''
}

// 计算属性
const isEditing = computed(() => !!props.book)

// 表单验证
const validateForm = () => {
  let isValid = true
  
  // 重置错误
  Object.assign(errors, {
    title: '',
    author: '',
    price: '',
    stock: '',
    category: ''
  })
  
  // 验书籍名
  if (!formData.title?.trim()) {
    errors.title = '请输入书名'
    isValid = false
  }
  
  // 验证作者
  if (!formData.author?.trim()) {
    errors.author = '请输入作者姓名'
    isValid = false
  }
  
  // 验证价格
  if (!formData.price || formData.price <= 0) {
    errors.price = '请输入有效的价格'
    isValid = false
  }
  
  // 验证库存
  if (formData.stock === null || formData.stock < 0) {
    errors.stock = '请输入有效的库存数量'
    isValid = false
  }
  
  // 验证分类
  if (!formData.category) {
    errors.category = '请选择分类'
    isValid = false
  }
  
  return isValid
}

// 监听器
watch(() => props.book, (newBook) => {
  if (newBook) {
    Object.assign(formData, {
      title: newBook.title || '',
      author: newBook.author || '',
      description: newBook.description || '',
      price: newBook.price || null,
      stock: newBook.stock || null,
      category: newBook.category_key || '',
    })
    // // 处理多图片
    // if (newBook.images && Array.isArray(newBook.images)) {
    //   imageList.value = newBook.images.map((img, index) => ({
    //     url: img.url || img,
    //     id: img.id || index
    //   }))
    // } else if (newBook.image_url) {
    //   imageList.value = [{ url: newBook.image_url, id: 0 }]
    // }
    imageList.value = []
    selectedFiles.value = []
  } else {
    resetForm()
  }
}, { immediate: true })

// 生命周期
onMounted(() => {
  // if (props.book && props.book.images) {
  //   imageList.value = props.book.images.map((img, index) => ({
  //     url: img.url || img,
  //     id: img.id || index
  //   }))
  // }
})

// 提交表单
const handleSubmit = async () => {
  if (!validateForm()) {
    toast.add({
      severity: 'warn',
      summary: '表单验证失败',
      detail: '请检查并填写所有必填字段',
      life: 3000
    })
    return
  }
  
  loading.value = true
  
  try {
    // 创建FormData对象
    const submitData = new FormData()
    
    // 添加基本字段
    submitData.append('title', formData.title)
    submitData.append('author', formData.author)
    submitData.append('description', formData.description || '')
    submitData.append('price', formData.price.toString())
    submitData.append('stock', formData.stock.toString())
    submitData.append('category', formData.category)
    
    // 添加图片文件
    selectedFiles.value.forEach(file => {
      submitData.append('images', file)
    })
    
    // 如果没有文件但有URL，添加URL数组
    if (selectedFiles.value.length === 0 && imageList.value.length > 0) {
      const imageUrls = imageList.value.map(img => img.url)
      submitData.append('imageUrls', JSON.stringify(imageUrls))
    }
    
    emit('save', submitData)
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '操作失败',
      detail: error.message || '操作失败，请重试',
      life: 3000
    })
  } finally {
    loading.value = false
  }
}

// 文件选择处理
const onFileSelect = (event) => {
  const files = event.files
  if (files && files.length > 0) {
    // 累积添加文件，而不是替换
    const newFiles = Array.from(files)
    selectedFiles.value = [...selectedFiles.value, ...newFiles]
    
    // 为新选择的文件创建预览
    Array.from(files).forEach((file, index) => {
      const reader = new FileReader()
      reader.onload = (e) => {
        imageList.value.push({
          url: e.target.result,
          id: Date.now() + index + Math.random(), // 确保唯一ID
          file: file  // 保存文件引用
        })
      }
      reader.readAsDataURL(file)
    })
    
    // 清空文件选择器，允许重复选择相同文件
    if (fileUpload.value) {
      fileUpload.value.clear()
    }
  }
}

// 修改移除图片的逻辑
const removeImage = (index) => {
  // 找到对应的文件索引
  const removedImage = imageList.value[index]
  const fileIndex = selectedFiles.value.findIndex(file => {
    return removedImage.file === file
  })
  
  // 移除预览图片
  imageList.value.splice(index, 1)
  
  // 移除对应的文件（如果找到）
  if (fileIndex !== -1) {
    selectedFiles.value.splice(fileIndex, 1)
  }
}

// 修改图片排序逻辑
const moveImageUp = (index) => {
  if (index > 0) {
    // 移动预览图片
    const image = imageList.value.splice(index, 1)[0]
    imageList.value.unshift(image)
    
    // 找到对应的文件并移动
    const fileIndex = selectedFiles.value.findIndex(file => {
      return image.file === file
    })
    
    if (fileIndex !== -1) {
      const file = selectedFiles.value.splice(fileIndex, 1)[0]
      selectedFiles.value.unshift(file)
    }
  }
}

// 添加通过URL添加图片的方法
const addImageUrl = () => {
  if (imageUrl.value.trim()) {
    imageList.value.push({
      url: imageUrl.value.trim(),
      id: Date.now() + Math.random(),
      file: null  // URL图片没有文件对象
    })
    imageUrl.value = ''
  }
}
</script>

<style scoped>
.book-form {
  max-width: 900px;
  margin: 0 auto;
  padding: 1.5rem;
}

.form-section {
  margin-bottom: 2rem;
  padding: 1.5rem;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #007bff;
}

.section-title {
  margin: 0 0 1.5rem 0;
  color: #2c3e50;
  font-size: 1.2rem;
  font-weight: 600;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
}

.form-field {
  display: flex;
  flex-direction: column;
}

.field-label {
  margin-bottom: 0.5rem;
  font-weight: 600;
  color: #495057;
}

.p-error {
  margin-top: 0.25rem;
  color: #e74c3c;
  font-size: 0.875rem;
}

.image-upload-section {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.image-gallery {
  background: white;
  border-radius: 8px;
  padding: 1rem;
  border: 1px solid #dee2e6;
}

.gallery-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid #dee2e6;
}

.gallery-title {
  font-weight: 600;
  color: #495057;
}

.gallery-hint {
  color: #6c757d;
  font-size: 0.875rem;
}

.image-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 1rem;
}

.image-item {
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  border: 2px solid transparent;
  transition: all 0.3s ease;
}

.image-item.is-cover {
  border-color: #007bff;
  box-shadow: 0 4px 12px rgba(0, 123, 255, 0.3);
}

.preview-image {
  width: 100%;
  height: 120px;
  object-fit: cover;
  display: block;
}

.image-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.image-item:hover .image-overlay {
  opacity: 1;
}

.image-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  padding: 0.5rem;
}

.cover-badge {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  padding: 0.25rem 0.5rem;
  background: #007bff;
  color: white;
  font-size: 0.75rem;
  font-weight: 600;
  margin: 0.5rem;
  border-radius: 4px;
  align-self: flex-start;
}

.upload-area {
  border: 2px dashed #dee2e6;
  border-radius: 8px;
  padding: 2rem;
  text-align: center;
  background: #f8f9fa;
  transition: all 0.3s ease;
}

.upload-area:hover {
  border-color: #007bff;
  background: #e3f2fd;
}

.upload-component {
  margin-bottom: 1rem;
}

.upload-hint {
  color: #6c757d;
}

.upload-icon {
  font-size: 2rem;
  color: #007bff;
  margin-bottom: 0.5rem;
}

.upload-note {
  font-size: 0.875rem;
  color: #007bff;
  margin-top: 0.5rem;
}

.url-input-section {
  padding: 1rem;
  background: white;
  border-radius: 8px;
  border: 1px solid #dee2e6;
}

.url-input-group {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

.url-input {
  flex: 1;
}


.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  margin-top: 2rem;
  padding-top: 1.5rem;
  border-top: 1px solid #dee2e6;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
  
  .image-grid {
    grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  }
  
  .url-input-group {
    flex-direction: column;
  }
  
  .promotion-options {
    flex-direction: column;
    gap: 1rem;
  }
  
  .form-actions {
    flex-direction: column;
  }
}
</style>