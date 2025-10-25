<template>
  <div class="admin-container">
    <!-- 页面标题 -->
    <div class="admin-header">
      <h1 class="admin-title">📚 管理后台</h1>
      <p class="admin-subtitle">管理书籍信息、订单和售后服务</p>
    </div>

    <!-- Toast 消息提示 -->
    <Toast />

    <!-- 标签页导航 -->
    <TabView v-model:activeIndex="activeTab" class="admin-tabs">
      <!-- 书籍管理标签页 -->
      <TabPanel header="书籍管理">
        <!-- 操作工具栏 -->
        <div class="admin-toolbar">
      <div class="toolbar-left">
        <Button 
          label="添加新书" 
          icon="pi pi-plus" 
          @click="showAddBookDialog" 
          class="p-button-success"
        />
        <Button 
          label="批量删除" 
          icon="pi pi-trash" 
          @click="confirmBatchDelete" 
          :disabled="!selectedBooks.length"
          class="p-button-danger"
        />
        <Button 
          label="导出数据" 
          icon="pi pi-download" 
          @click="exportBooks" 
          class="p-button-info"
        />
      </div>
      
      <!-- 搜索和筛选区域 -->
      <div class="toolbar-center">
        <!-- 分类筛选 -->
        <div class="filter-group">
          <label class="filter-label">分类:</label>
          <Select 
            v-model="selectedCategory" 
            :options="categoryOptions" 
            optionLabel="label" 
            optionValue="value"
            placeholder="选择分类" 
            class="category-select"
            @change="handleCategoryChange"
          />
        </div>
        
        <!-- 搜索框 -->
        <div class="filter-group">
          <InputText 
            v-model="searchQuery"
            placeholder="搜索图书、作者..." 
            type="text" 
            class="search-input"
            @keyup.enter="handleSearch"
            @input="handleSearchInput"
          />
          <Button 
            icon="pi pi-search" 
            class="p-button-outlined search-btn"
            @click="handleSearch"
          />
        </div>
        
        <!-- 清除筛选 -->
        <Button 
          v-if="searchQuery || selectedCategory" 
          label="清除筛选" 
          icon="pi pi-times" 
          class="p-button-outlined p-button-secondary"
          @click="clearFilters"
        />
      </div>
      
      <!-- 右侧用户操作 -->
      <div class="toolbar-right">
        <div class="user-info">
          <Avatar 
            :label="username.charAt(0).toUpperCase()" 
            shape="circle" 
            class="bg-primary text-primary-contrast"
          />
          <span class="username">{{ username }}</span>
          <Button 
            label="退出登录" 
            icon="pi pi-sign-out" 
            class="p-button-outlined p-button-danger logout-btn"
            @click="handleLogout"
          />
        </div>
      </div>
    </div>

    <!-- 数据表格 -->
    <DataTable 
      v-model:selection="selectedBooks"
      :value="books" 
      :loading="loading"
      :paginator="true" 
      :rows="pageSize"
      :totalRecords="totalRecords"
      :lazy="true"
      @page="onPageChange"
      @sort="onSort"
      dataKey="id"
      selectionMode="multiple"
      responsiveLayout="scroll"
      class="books-table"
      stripedRows
      showGridlines
    >
      <!-- 选择列 -->
      <Column selectionMode="multiple" headerStyle="width: 3rem"></Column>
      
      <!-- 书籍封面 -->
      <Column header="封面" headerStyle="width: 8rem">
        <template #body="slotProps">
          <div class="book-cover">
            <!-- 书籍图片，默认是第一张 -->
            <img 
              v-if="slotProps.data.image_url" 
              :src="slotProps.data.image_url" 
              :alt="slotProps.data.title"
              class="cover-image"
              @error="handleImageError"
            />
            <div v-else class="no-cover">
              <i class="pi pi-image"></i>
            </div>
          </div>
        </template>
      </Column>
      
      <!-- 书籍信息 -->
      <Column field="title" header="书名" sortable>
        <template #body="slotProps">
          <div class="book-info">
            <div class="book-title">{{ slotProps.data.title }}</div>
            <div class="book-author">{{ slotProps.data.author }}</div>
          </div>
        </template>
      </Column>
      
      <!-- 分类 -->
      <Column field="category" header="分类" sortable>
        <template #body="slotProps">
          <Tag 
            :value="slotProps.data.category" 
            :severity="getCategorySeverity(slotProps.data.category_key)"
          />
        </template>
      </Column>
      
      <!-- 价格信息 -->
      <Column header="价格" sortable field="price">
        <template #body="slotProps">
          <div class="price-info">
            <div class="original-price">¥{{ slotProps.data.price }}</div>
            <div v-if="slotProps.data.current_promotion" class="promotion-info">
              <div class="promotion-price">¥{{ slotProps.data.promotion_price }}</div>
              <Tag 
                :value="slotProps.data.current_promotion.name" 
                severity="success" 
                class="promotion-tag"
              />
            </div>
          </div>
        </template>
      </Column>
      
      <!-- 库存 -->
      <Column field="stock" header="库存" sortable>
        <template #body="slotProps">
          <Tag 
            :value="slotProps.data.stock" 
            :severity="getStockSeverity(slotProps.data.stock)"
          />
        </template>
      </Column>
      
      <!-- 创建时间 -->
      <Column field="create_time" header="创建时间" sortable>
        <template #body="slotProps">
          {{ formatDate(slotProps.data.create_time) }}
        </template>
      </Column>
      
      <!-- 操作列 -->
      <Column header="操作" headerStyle="width: 12rem">
        <template #body="slotProps">
          <div class="action-buttons">
            <Button 
              icon="pi pi-eye" 
              class="p-button-rounded p-button-info p-button-sm" 
              @click="viewBook(slotProps.data)"
              v-tooltip.top="'查看详情'"
            />
            <Button 
              icon="pi pi-pencil" 
              class="p-button-rounded p-button-success p-button-sm" 
              @click="editBook(slotProps.data)"
              v-tooltip.top="'编辑书籍'"
            />
            <Button 
              icon="pi pi-percentage" 
              class="p-button-rounded p-button-warning p-button-sm" 
              @click="managePromotions(slotProps.data)"
              v-tooltip.top="'管理促销'"
            />
            <Button 
              icon="pi pi-trash" 
              class="p-button-rounded p-button-danger p-button-sm" 
              @click="confirmDelete(slotProps.data)"
              v-tooltip.top="'删除书籍'"
            />
          </div>
        </template>
      </Column>
    </DataTable>

    <!-- 优化后的书籍详情对话框 -->
    <Dialog 
      v-model:visible="bookDetailVisible" 
      :header="currentBook?.title" 
      :style="{width: '80vw', maxWidth: '1000px'}" 
      :modal="true"
      class="book-detail-dialog"
    >
      <div v-if="currentBook" class="book-detail">
        <div class="detail-content">
          <!-- 左侧图片轮播 -->
          <div class="detail-images">
            <Galleria 
              v-if="currentBook.images && currentBook.images.length > 0"
              :value="currentBook.images" 
              :responsiveOptions="responsiveOptions"
              :numVisible="4"
              :circular="true"
              :showItemNavigators="true"
              :showThumbnails="true"
              :showItemNavigatorsOnHover="true"
              :showIndicators="true"
              class="book-gallery"
            >
              <template #item="slotProps">
                <img 
                  :src="slotProps.item.url" 
                  :alt="currentBook.title"
                  class="gallery-image"
                  @error="handleImageError"
                />
              </template>
              <template #thumbnail="slotProps">
                <img 
                  :src="slotProps.item.url" 
                  :alt="currentBook.title"
                  class="gallery-thumbnail"
                  @error="handleImageError"
                />
              </template>
            </Galleria>
            <div v-else class="no-images">
              <i class="pi pi-image" style="font-size: 3rem; color: #ccc;"></i>
              <p>暂无图片</p>
            </div>
          </div>
          
          <!-- 右侧书籍信息 -->
          <div class="detail-info">
            <h2 class="book-title">{{ currentBook.title }}</h2>
            <div class="info-grid">
              <div class="info-item">
                <label>作者：</label>
                <span>{{ currentBook.author }}</span>
              </div>
              <div class="info-item">
                <label>分类：</label>
                <Tag :value="currentBook.category" :severity="getCategorySeverity(currentBook.category_key)" />
              </div>
              <div class="info-item">
                <label>价格：</label>
                <div class="price-display">
                  <span class="current-price">¥{{ currentBook.price }}</span>
                  <span v-if="currentBook.current_promotion" class="promotion-price">
                    促销价：¥{{ currentBook.promotion_price }}
                  </span>
                </div>
              </div>
              <div class="info-item">
                <label>库存：</label>
                <Tag :value="currentBook.stock" :severity="getStockSeverity(currentBook.stock)" />
              </div>
              <div class="info-item">
                <label>创建时间：</label>
                <span>{{ formatDate(currentBook.create_time) }}</span>
              </div>
              <div v-if="currentBook.current_promotion" class="info-item promotion-info">
                <label>当前促销：</label>
                <div class="promotion-details">
                  <Tag :value="currentBook.current_promotion.name" severity="success" />
                  <span class="promotion-desc">
                    {{ getPromotionDescription(currentBook.current_promotion) }}
                  </span>
                </div>
              </div>
            </div>
            <div class="description-section">
              <label>描述：</label>
              <p class="description-text">{{ currentBook.description || '暂无描述' }}</p>
            </div>
            
            <!-- 快速操作按钮 -->
            <div class="quick-actions">
              <Button 
                label="编辑书籍" 
                icon="pi pi-pencil" 
                class="p-button-success"
                @click="editBookFromDetail"
              />
              <Button 
                label="管理促销" 
                icon="pi pi-percentage" 
                class="p-button-warning"
                @click="managePromotionsFromDetail"
              />
            </div>
          </div>
        </div>
      </div>
    </Dialog>

    <!-- 书籍编辑对话框 -->
    <Dialog 
      v-model:visible="bookFormVisible" 
      :header="isEditing ? '编辑书籍' : '添加书籍'" 
      :style="{width: '60vw'}" 
      :modal="true"
    >
      <BookForm 
        v-if="bookFormVisible"
        :book="currentBook" 
        :categories="categories"
        @save="onBookSave" 
        @cancel="bookFormVisible = false"
      />
    </Dialog>

    <!-- 促销管理对话框 -->
    <Dialog 
      v-model:visible="promotionVisible" 
      :header="`管理促销 - ${currentBook?.title}`" 
      :style="{width: '70vw'}" 
      :modal="true"
    >
      <PromotionManager 
        v-if="promotionVisible && currentBook"
        :book="currentBook" 
        @close="promotionVisible = false"
        @updated="refreshBooks"
      />
    </Dialog>

    <!-- 删除确认对话框 -->
    <ConfirmDialog />
      </TabPanel>
      
      <!-- 订单管理标签页 -->
      <TabPanel header="订单管理">
        <div class="orders-management">
          <h2 class="section-title">订单管理</h2>
          <DataTable 
            :value="adminOrders" 
            :loading="ordersLoading"
            :paginator="true" 
            :rows="10"
            responsiveLayout="scroll"
            class="orders-table"
            stripedRows
            showGridlines
          >
            <Column field="order_number" header="订单号" sortable></Column>
            <Column field="user.username" header="用户" sortable></Column>
            <Column field="total_amount" header="金额" sortable>
              <template #body="slotProps">
                ¥{{ slotProps.data.total_amount.toFixed(2) }}
              </template>
            </Column>
            <Column field="status" header="状态" sortable>
              <template #body="slotProps">
                <Tag 
                  :value="getOrderStatusLabel(slotProps.data.status)" 
                  :severity="getOrderStatusSeverity(slotProps.data.status)"
                />
              </template>
            </Column>
            <Column field="created_at" header="创建时间" sortable>
              <template #body="slotProps">
                {{ formatDate(slotProps.data.created_at) }}
              </template>
            </Column>
            <Column header="操作">
              <template #body="slotProps">
                <div class="action-buttons">
                  <Button 
                    icon="pi pi-eye" 
                    class="p-button-rounded p-button-info p-button-sm" 
                    @click="viewOrderDetail(slotProps.data)"
                    v-tooltip.top="'查看详情'"
                  />
                  <Button 
                    v-if="slotProps.data.status === 'paid'"
                    icon="pi pi-send" 
                    class="p-button-rounded p-button-success p-button-sm" 
                    @click="shipOrder(slotProps.data.id)"
                    v-tooltip.top="'发货'"
                  />

                </div>
              </template>
            </Column>
          </DataTable>
        </div>
      </TabPanel>
      
      <!-- 售后管理标签页 -->
      <TabPanel header="售后管理">
        <div class="after-sale-management">
          <h2 class="section-title">售后管理</h2>
          
          <!-- 售后状态筛选 -->
          <div class="filter-toolbar">
            <div class="filter-group">
              <label class="filter-label">状态:</label>
              <Select 
                v-model="selectedAfterSaleStatus" 
                :options="afterSaleStatusOptions" 
                optionLabel="label" 
                optionValue="value"
                placeholder="选择状态" 
                class="status-select"
                @change="loadAfterSales"
              />
            </div>
          </div>
          
          <DataTable 
            :value="afterSales" 
            :loading="afterSalesLoading"
            :paginator="true" 
            :rows="10"
            responsiveLayout="scroll"
            class="after-sales-table"
            stripedRows
            showGridlines
          >
            <Column field="id" header="售后ID" sortable></Column>
            <Column field="order_number" header="订单号" sortable></Column>
            <Column field="user_name" header="用户" sortable></Column>
            <Column field="type" header="售后类型" sortable>
              <template #body="slotProps">
                <Tag 
                  :value="getAfterSaleTypeLabel(slotProps.data.type)" 
                  severity="info"
                />
              </template>
            </Column>
            <Column field="refund_amount" header="退款金额" sortable>
              <template #body="slotProps">
                <span v-if="slotProps.data.refund_amount">
                  ¥{{ slotProps.data.refund_amount.toFixed(2) }}
                </span>
                <span v-else>-</span>
              </template>
            </Column>
            <Column field="status" header="状态" sortable>
              <template #body="slotProps">
                <Tag 
                  :value="getAfterSaleStatusLabel(slotProps.data.status)" 
                  :severity="getAfterSaleStatusSeverity(slotProps.data.status)"
                />
              </template>
            </Column>
            <Column field="created_at" header="申请时间" sortable>
              <template #body="slotProps">
                {{ formatDate(slotProps.data.created_at) }}
              </template>
            </Column>
            <Column header="操作">
              <template #body="slotProps">
                <div class="action-buttons">
                  <Button 
                    icon="pi pi-eye" 
                    class="p-button-rounded p-button-info p-button-sm" 
                    @click="viewAfterSaleDetail(slotProps.data)"
                    v-tooltip.top="'查看详情'"
                  />
                  <Button 
                    v-if="slotProps.data.status === 'pending'"
                    icon="pi pi-check" 
                    class="p-button-rounded p-button-success p-button-sm" 
                    @click="approveAfterSale(slotProps.data.id)"
                    v-tooltip.top="'通过'"
                  />
                  <Button 
                    v-if="slotProps.data.status === 'pending'"
                    icon="pi pi-times" 
                    class="p-button-rounded p-button-danger p-button-sm" 
                    @click="rejectAfterSale(slotProps.data.id)"
                    v-tooltip.top="'拒绝'"
                  />
                  <Button 
                    v-if="slotProps.data.status === 'approved'"
                    icon="pi pi-check-circle" 
                    class="p-button-rounded p-button-warning p-button-sm" 
                    @click="completeAfterSale(slotProps.data.id)"
                    v-tooltip.top="'完成处理'"
                  />
                </div>
              </template>
            </Column>
          </DataTable>
        </div>
      </TabPanel>
    </TabView>
    
    <!-- 订单详情对话框 -->
    <Dialog 
      v-model:visible="orderDetailVisible" 
      :header="`订单详情 - ${currentOrder?.order_number}`" 
      :style="{width: '80vw', maxWidth: '1000px'}" 
      :modal="true"
      class="order-detail-dialog"
    >
      <div v-if="currentOrder" class="order-detail">
        <div class="detail-content">
          <!-- 订单基本信息 -->
          <div class="order-info-section">
            <h3 class="section-title">订单信息</h3>
            <div class="info-grid">
              <div class="info-item">
                <label>订单号：</label>
                <span>{{ currentOrder.order_number }}</span>
              </div>
              <div class="info-item">
                <label>用户：</label>
                <span>{{ currentOrder.user?.username || '未知用户' }}</span>
              </div>
              <div class="info-item">
                <label>订单状态：</label>
                <Tag 
                  :value="getOrderStatusLabel(currentOrder.status)" 
                  :severity="getOrderStatusSeverity(currentOrder.status)"
                />
              </div>
              <div class="info-item">
                <label>订单金额：</label>
                <span class="amount">¥{{ currentOrder.total_amount?.toFixed(2) }}</span>
              </div>
              <div class="info-item">
                <label>创建时间：</label>
                <span>{{ formatDate(currentOrder.created_at) }}</span>
              </div>
              <div class="info-item">
                <label>更新时间：</label>
                <span>{{ formatDate(currentOrder.updated_at) }}</span>
              </div>
            </div>
          </div>
          
          <!-- 收货地址信息 -->
          <div class="address-section" v-if="currentOrder.address">
            <h3 class="section-title">收货地址</h3>
            <div class="address-info">
              <p><strong>收货人：</strong>{{ currentOrder.address.recipient_name }}</p>
              <p><strong>联系电话：</strong>{{ currentOrder.address.phone }}</p>
              <p><strong>收货地址：</strong>{{ currentOrder.address.full_address }}</p>
              <p v-if="currentOrder.address.postal_code"><strong>邮政编码：</strong>{{ currentOrder.address.postal_code }}</p>
            </div>
          </div>
          
          <!-- 商品列表 -->
          <div class="items-section">
            <h3 class="section-title">商品列表</h3>
            <DataTable 
              :value="currentOrder.items" 
              responsiveLayout="scroll"
              class="items-table"
              stripedRows
            >
              <Column header="商品">
                <template #body="slotProps">
                  <div class="item-info">
                    <img 
                      v-if="slotProps.data.book?.image_url" 
                      :src="slotProps.data.book.image_url" 
                      :alt="slotProps.data.book.title"
                      class="item-image"
                    />
                    <div class="item-details">
                      <div class="item-title">{{ slotProps.data.book?.title || '未知商品' }}</div>
                      <div class="item-author">{{ slotProps.data.book?.author || '未知作者' }}</div>
                    </div>
                  </div>
                </template>
              </Column>
              <Column field="price" header="单价">
                <template #body="slotProps">
                  ¥{{ slotProps.data.price?.toFixed(2) }}
                </template>
              </Column>
              <Column field="quantity" header="数量"></Column>
              <Column header="小计">
                <template #body="slotProps">
                  ¥{{ slotProps.data.subtotal?.toFixed(2) }}
                </template>
              </Column>
            </DataTable>
          </div>
        </div>
      </div>
    </Dialog>
    
    <!-- 售后详情对话框 -->
    <Dialog 
      v-model:visible="afterSaleDetailVisible" 
      :header="`售后详情 - #${currentAfterSale?.id}`" 
      :style="{width: '70vw', maxWidth: '800px'}" 
      :modal="true"
      class="after-sale-detail-dialog"
    >
      <div v-if="currentAfterSale" class="after-sale-detail">
        <div class="detail-content">
          <!-- 售后基本信息 -->
          <div class="after-sale-info-section">
            <h3 class="section-title">售后信息</h3>
            <div class="info-grid">
              <div class="info-item">
                <label>售后ID：</label>
                <span>{{ currentAfterSale.id }}</span>
              </div>
              <div class="info-item">
                <label>订单号：</label>
                <span>{{ currentAfterSale.order_number }}</span>
              </div>
              <div class="info-item">
                <label>用户：</label>
                <span>{{ currentAfterSale.user_name }}</span>
              </div>
              <div class="info-item">
                <label>售后类型：</label>
                <Tag 
                  :value="getAfterSaleTypeLabel(currentAfterSale.type)" 
                  severity="info"
                />
              </div>
              <div class="info-item">
                <label>售后状态：</label>
                <Tag 
                  :value="getAfterSaleStatusLabel(currentAfterSale.status)" 
                  :severity="getAfterSaleStatusSeverity(currentAfterSale.status)"
                />
              </div>
              <div class="info-item" v-if="currentAfterSale.refund_amount">
                <label>退款金额：</label>
                <span class="amount">¥{{ currentAfterSale.refund_amount?.toFixed(2) }}</span>
              </div>
              <div class="info-item">
                <label>申请时间：</label>
                <span>{{ formatDate(currentAfterSale.created_at) }}</span>
              </div>
              <div class="info-item" v-if="currentAfterSale.updated_at">
                <label>更新时间：</label>
                <span>{{ formatDate(currentAfterSale.updated_at) }}</span>
              </div>
            </div>
          </div>
          
          <!-- 售后原因 -->
          <div class="reason-section">
            <h3 class="section-title">申请原因</h3>
            <div class="reason-content">
              <p>{{ currentAfterSale.reason }}</p>
            </div>
          </div>
          
          <!-- 管理员备注 -->
          <div class="admin-note-section" v-if="currentAfterSale.admin_note">
            <h3 class="section-title">管理员备注</h3>
            <div class="admin-note-content">
              <p>{{ currentAfterSale.admin_note }}</p>
            </div>
          </div>
          
          <!-- 关联订单信息 -->
          <div class="related-order-section" v-if="currentAfterSale.order">
            <h3 class="section-title">关联订单</h3>
            <div class="order-summary">
              <p><strong>订单号：</strong>{{ currentAfterSale.order.order_number }}</p>
              <p><strong>订单金额：</strong>¥{{ currentAfterSale.order.total_amount?.toFixed(2) }}</p>
              <p><strong>订单状态：</strong>
                <Tag 
                  :value="getOrderStatusLabel(currentAfterSale.order.status)" 
                  :severity="getOrderStatusSeverity(currentAfterSale.order.status)"
                />
              </p>
            </div>
          </div>
        </div>
        
        <!-- 操作按钮 -->
        <div class="action-section" v-if="currentAfterSale.status === 'pending'">
          <div class="action-buttons">
            <Button 
              label="通过申请" 
              icon="pi pi-check" 
              class="p-button-success"
              @click="approveAfterSale(currentAfterSale.id)"
            />
            <Button 
              label="拒绝申请" 
              icon="pi pi-times" 
              class="p-button-danger"
              @click="rejectAfterSale(currentAfterSale.id)"
            />
          </div>
        </div>
        
        <div class="action-section" v-else-if="currentAfterSale.status === 'approved'">
          <div class="action-buttons">
            <Button 
              label="完成处理" 
              icon="pi pi-check-circle" 
              class="p-button-warning"
              @click="completeAfterSale(currentAfterSale.id)"
            />
          </div>
        </div>
      </div>
    </Dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { useToast } from 'primevue/usetoast'
import { useConfirm } from 'primevue/useconfirm'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import DataTable from 'primevue/datatable'
import Column from 'primevue/column'
import Button from 'primevue/button'
import InputText from 'primevue/inputtext'
import Select from 'primevue/select'
import Avatar from 'primevue/avatar'
import Dialog from 'primevue/dialog'
import Tag from 'primevue/tag'
import Toast from 'primevue/toast'
import ConfirmDialog from 'primevue/confirmdialog'
import Galleria from 'primevue/galleria'
import TabView from 'primevue/tabview'
import TabPanel from 'primevue/tabpanel'
import BookForm from '@/components/BookForm.vue'
import PromotionManager from '@/components/PromotionManager.vue'
import { bookService } from '@/services/bookService'
import { categoryService } from '@/services/categoryService'
import afterSaleService from '@/services/afterSaleService'
import api from '@/utils/api'

// 组合式API
const toast = useToast()
const confirm = useConfirm()
const router = useRouter()
const userStore = useUserStore()

// 标签页状态
const activeTab = ref(0)

// 响应式数据
const books = ref([])
const selectedBooks = ref([])
const categories = ref([])
const loading = ref(false)
const totalRecords = ref(0)
const pageSize = ref(10)
const currentPage = ref(0)
const sortField = ref('')
const sortOrder = ref(1)

// 订单管理数据
const adminOrders = ref([])
const ordersLoading = ref(false)

// 售后管理数据
const afterSales = ref([])
const afterSalesLoading = ref(false)
const selectedAfterSaleStatus = ref('')
const afterSaleStatusOptions = ref([
  { value: '', label: '全部状态' },
  { value: 'pending', label: '待处理' },
  { value: 'approved', label: '已通过' },
  { value: 'rejected', label: '已拒绝' },
  { value: 'completed', label: '已完成' }
])

// 搜索和筛选相关
const searchQuery = ref('')
const selectedCategory = ref('')

// 分类选项
const categoryOptions = ref([
  { value: '', label: '全部分类' },
  { value: 'FICTION', label: '小说' },
  { value: 'SCIENCE_FICTION', label: '科幻' },
  { value: 'FANTASY', label: '奇幻' },
  { value: 'MYSTERY', label: '悬疑' },
  { value: 'BIOGRAPHY', label: '传记' },
  { value: 'HISTORY', label: '历史' },
  { value: 'TECHNOLOGY', label: '科技' },
  { value: 'PHILOSOPHY', label: '哲学' }
])

// 搜索防抖定时器
let searchTimeout = null

// 对话框状态
const bookDetailVisible = ref(false)
const bookFormVisible = ref(false)
const promotionVisible = ref(false)
const currentBook = ref(null)
const isEditing = ref(false)

// 详情对话框数据
const orderDetailVisible = ref(false)
const afterSaleDetailVisible = ref(false)
const currentOrder = ref(null)
const currentAfterSale = ref(null)
const loadingOrderDetail = ref(false)
const loadingAfterSaleDetail = ref(false)

// 轮播图响应式配置
const responsiveOptions = ref([
  {
    breakpoint: '1024px',
    numVisible: 3
  },
  {
    breakpoint: '768px',
    numVisible: 2
  },
  {
    breakpoint: '560px',
    numVisible: 1
  }
])



// 计算属性
const username = computed(() => userStore.username || 'Admin')

// 消息提示方法
const showError = (summary, detail) => {
  toast.add({
    severity: 'error',
    summary,
    detail,
    life: 3000
  })
}

const showSuccess = (summary, detail) => {
  toast.add({
    severity: 'success',
    summary,
    detail,
    life: 3000
  })
}

const showInfo = (summary, detail) => {
  toast.add({
    severity: 'info',
    summary,
    detail,
    life: 3000
  })
}

const showWarn = (summary, detail) => {
  toast.add({ 
    severity: 'warn', 
    summary, 
    detail, 
    life: 4000 
  })
}

// 监听排序变化
watch([sortField, sortOrder], () => {
  // 当排序变化时，重置到第一页并重新加载
  currentPage.value = 0
  loadBooks()
}, { deep: true })

// 生命周期
onMounted(async () => {
  await loadBooks()
  await loadOrders()
  await loadAfterSales()
})

// 监听标签页切换
watch(activeTab, (newTab) => {
  if (newTab === 1) { // 订单管理标签页
    loadOrders()
  } else if (newTab === 2) { // 售后管理标签页
    loadAfterSales()
  }
})

// 方法
// 图片错误处理
const handleImageError = (event) => {
  console.warn('图片加载失败:', event.target.src)
  event.target.style.display = 'none'
}

// 加载书籍列表
const loadBooks = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value + 1,
      per_page: pageSize.value,
    }
    
    // 添加搜索参数
    if (searchQuery.value.trim()) {
      params.search = searchQuery.value.trim()
    }
    
    // 添加分类筛选参数
    if (selectedCategory.value) {
      params.category = selectedCategory.value
    }
    
    // 添加排序参数
    if (sortField.value) {
      params.sort_by = sortField.value
      params.sort_order = sortOrder.value === 1 ? 'asc' : 'desc'
    }
    
    console.log('请求参数:', params)
    const response = await bookService.getBooks(params)
    console.log('API 响应:', response)
    
    if (response && response.books) {
      books.value = response.books
      totalRecords.value = response.pagination?.total || 0
    } else {
      console.error('响应格式错误:', response)
      throw new Error('服务器返回的数据格式不正确')
    }
  } catch (error) {
    console.error('加载书籍失败:', error)
    showError('加载失败', error.message || '无法加载书籍列表')
  } finally {
    loading.value = false
  }
}

const refreshBooks = () => {
  loadBooks()
}

const onPageChange = (event) => {
  currentPage.value = event.page
  loadBooks()
}

const onSort = (event) => {
  sortField.value = event.sortField
  sortOrder.value = event.sortOrder
  currentPage.value = 0  // 重置到第一页
  loadBooks()
}

// 搜索和筛选处理方法
const handleSearch = () => {
  currentPage.value = 0
  loadBooks()
}

const handleSearchInput = () => {
  // 防抖搜索
  if (searchTimeout) {
    clearTimeout(searchTimeout)
  }
  searchTimeout = setTimeout(() => {
    currentPage.value = 0
    loadBooks()
  }, 500)
}

const handleCategoryChange = () => {
  currentPage.value = 0
  loadBooks()
}

const clearFilters = () => {
  searchQuery.value = ''
  selectedCategory.value = ''
  currentPage.value = 0
  loadBooks()
}

// 退出登录
const handleLogout = () => {
  confirm.require({
    message: '确定要退出登录吗？',
    header: '退出确认',
    icon: 'pi pi-exclamation-triangle',
    acceptLabel: '确定',
    rejectLabel: '取消',
    accept: () => {
      userStore.logout()
      showSuccess('退出成功', '已成功退出登录')
      router.push({ name: 'auth' })
    }
  })
}

// 书籍操作
const showAddBookDialog = () => {
  currentBook.value = null
  isEditing.value = false
  bookFormVisible.value = true
}

const viewBook = (book) => {
  currentBook.value = book
  bookDetailVisible.value = true
}

const editBook = (book) => {
  currentBook.value = { ...book }
  isEditing.value = true
  bookFormVisible.value = true
}

// 从详情页编辑
const editBookFromDetail = () => {
  bookDetailVisible.value = false
  isEditing.value = true
  bookFormVisible.value = true
}

// 从详情页管理促销
const managePromotionsFromDetail = () => {
  bookDetailVisible.value = false
  promotionVisible.value = true
}

const onBookSave = async (bookData) => {
  try {
    let response
    
    if (bookData instanceof FormData) {
      // 修复：FormData 也需要区分创建和编辑模式
      if (isEditing.value && currentBook.value) {
        response = await api.put(`/books/${currentBook.value.id}`, bookData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
      } else {
        response = await api.post('/books', bookData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
      }
    } else {
      if (isEditing.value && currentBook.value) {
        response = await api.put(`/books/${currentBook.value.id}`, bookData)
      } else {
        response = await api.post('/books', bookData)
      }
    }
    
    showSuccess('操作成功', isEditing.value ? '书籍更新成功！' : '书籍创建成功！')
    await loadBooks()
    bookFormVisible.value = false
    currentBook.value = null
    isEditing.value = false
    
  } catch (error) {
    console.error('保存书籍失败:', error)
    showError('保存失败', error.message || '保存书籍时发生错误')
  }
}

const confirmDelete = (book) => {
  confirm.require({
    message: `确定要删除《${book.title}》吗？此操作不可撤销。`,
    header: '删除确认',
    icon: 'pi pi-exclamation-triangle',
    accept: () => deleteBook(book.id)
  })
}

const deleteBook = async (bookId) => {
  try {
    await bookService.deleteBook(bookId)
    toast.add({
      severity: 'success',
      summary: '删除成功',
      detail: '书籍已删除',
      life: 3000
    })
    await loadBooks()
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '删除失败',
      detail: error.message || '删除失败，请重试',
      life: 3000
    })
  }
}

const confirmBatchDelete = () => {
  if (!selectedBooks.value.length) return
  
  confirm.require({
    message: `确定要删除选中的 ${selectedBooks.value.length} 本书籍吗？此操作不可撤销。`,
    header: '批量删除确认',
    icon: 'pi pi-exclamation-triangle',
    accept: batchDeleteBooks
  })
}

const batchDeleteBooks = async () => {
  try {
    const bookIds = selectedBooks.value.map(book => book.id)
    await bookService.batchDeleteBooks(bookIds)
    toast.add({
      severity: 'success',
      summary: '批量删除成功',
      detail: `已删除 ${bookIds.length} 本书籍`,
      life: 3000
    })
    selectedBooks.value = []
    await loadBooks()
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '批量删除失败',
      detail: error.message || '批量删除失败，请重试',
      life: 3000
    })
  }
}

// 促销管理
const managePromotions = (book) => {
  currentBook.value = book
  promotionVisible.value = true
}
// ... existing code ...
async function exportBooks() {
  try {
    loading.value = true
    showInfo('导出中', '正在生成书籍数据文件，请稍候...')
    
    console.log('开始导出书籍数据...')
    
    // 由于响应拦截器只返回 data，直接使用返回的数据
    const data = await bookService.exportBooks()
    
    console.log('导出响应:', {
      data: data ? data.substring(0, 100) + '...' : 'null'
    })
    
    // 检查响应数据
    if (!data) {
      throw new Error('导出的数据为空')
    }
    
    // 检查数据内容
    if (data.includes('undefined') || data.trim() === '') {
      throw new Error('导出的数据包含无效内容')
    }
    
    // 创建Blob对象
    const blob = new Blob([data], {
      type: 'text/plain;charset=utf-8'
    })
    
    // 创建下载链接
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    
    // 生成文件名
    const now = new Date()
    const timestamp = now.getFullYear() + 
                     String(now.getMonth() + 1).padStart(2, '0') + 
                     String(now.getDate()).padStart(2, '0') + '_' +
                     String(now.getHours()).padStart(2, '0') + 
                     String(now.getMinutes()).padStart(2, '0') + 
                     String(now.getSeconds()).padStart(2, '0')
    
    const filename = `books_export_${timestamp}.txt`
    link.download = filename
    
    // 触发下载
    document.body.appendChild(link)
    link.click()
    
    // 清理
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    
    showSuccess('导出成功', `书籍数据已导出为文件: ${filename}`)
    console.log('导出完成')
    
  } catch (error) {
    console.error('导出失败:', error)
    showError('导出失败', error.message || '导出过程中发生未知错误')
  } finally {
    loading.value = false
  }
}
// ... existing code ...

// 工具函数
const getCategorySeverity = (categoryKey) => {
  const severityMap = {
    'FICTION': 'info',
    'SCIENCE_FICTION': 'success',
    'FANTASY': 'warning',
    'MYSTERY': 'danger',
    'BIOGRAPHY': 'secondary',
    'HISTORY': 'info',
    'TECHNOLOGY': 'success',
    'PHILOSOPHY': 'warning'
  }
  return severityMap[categoryKey] || 'info'
}

const getStockSeverity = (stock) => {
  if (stock === 0) return 'danger'
  if (stock < 10) return 'warning'
  return 'success'
}

const formatDate = (dateString) => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleDateString('zh-CN')
}

// 获取促销描述
const getPromotionDescription = (promotion) => {
  if (!promotion) return ''
  
  const { type, value } = promotion
  switch (type) {
    case 'PERCENTAGE':
      return `${value}% 折扣`
    case 'FIXED_AMOUNT':
      return `减 ¥${value}`
    case 'BUY_ONE_GET_ONE':
      return '买一送一'
    default:
      return '特殊优惠'
  }
}

// 订单管理方法
const loadOrders = async () => {
  ordersLoading.value = true
  try {
    // 调用真实的订单API
    const response = await api.get('/admin/orders')
    adminOrders.value = response.orders || response || []
  } catch (error) {
    console.error('加载订单失败:', error)
    showError('加载失败', error.message || '无法加载订单列表')
  } finally {
    ordersLoading.value = false
  }
}

const getOrderStatusLabel = (status) => {
  const statusMap = {
    'pending': '待付款',
    'paid': '已付款',
    'shipped': '已发货',
    'delivered': '已送达',
    'completed': '已完成',
    'cancelled': '已取消'
  }
  return statusMap[status] || status
}

const getOrderStatusSeverity = (status) => {
  const severityMap = {
    'pending': 'warning',
    'paid': 'info',
    'shipped': 'info',
    'delivered': 'success',
    'completed': 'success',
    'cancelled': 'danger'
  }
  return severityMap[status] || 'info'
}

// 查看订单详情
const viewOrderDetail = async (order) => {
  try {
    loadingOrderDetail.value = true
    const response = await api.get(`/admin/orders/${order.id}`)
    currentOrder.value = response
    orderDetailVisible.value = true
  } catch (error) {
    console.error('获取订单详情失败:', error)
    showError('获取失败', error.message || '无法获取订单详情')
  } finally {
    loadingOrderDetail.value = false
  }
}

const shipOrder = (orderId) => {
  confirm.require({
    message: '确定要将此订单标记为已发货吗？',
    header: '发货确认',
    icon: 'pi pi-exclamation-triangle',
    accept: async () => {
      try {
        // 调用发货API
        await api.post(`/admin/orders/${orderId}/ship`)
        showSuccess('发货成功', '订单已标记为已发货')
        await loadOrders() // 重新加载订单列表
      } catch (error) {
        console.error('发货失败:', error)
        showError('操作失败', error.message || '发货操作失败')
      }
    }
  })
}

// 售后管理方法
const loadAfterSales = async () => {
  try {
    afterSalesLoading.value = true
    const params = {}
    if (selectedAfterSaleStatus.value) {
      params.status = selectedAfterSaleStatus.value
    }
    const response = await afterSaleService.getAllAfterSales(params)
    afterSales.value = response.after_sales || []
  } catch (error) {
    console.error('加载售后申请失败:', error)
    showError('加载失败', error.message || '无法加载售后申请列表')
  } finally {
    afterSalesLoading.value = false
  }
}

const getAfterSaleTypeLabel = (type) => {
  const typeMap = {
    'refund': '退货退款',
    'exchange': '换货',
    'refund_only': '仅退款'
  }
  return typeMap[type] || type
}

// 删除订单
const deleteOrder = async (orderId) => {
  try {
    await api.delete(`/orders/${orderId}`)
    showSuccess('成功', '订单已删除')
    loadOrders() // 删除后刷新订单列表
  } catch (error) {
    console.error('删除订单失败:', error)
    showError('删除失败', error.message || '删除订单失败，请重试')
  }
}

const getAfterSaleStatusLabel = (status) => {
  const statusMap = {
    'pending': '待处理',
    'approved': '已通过',
    'rejected': '已拒绝',
    'completed': '已完成'
  }
  return statusMap[status] || status
}

const getAfterSaleStatusSeverity = (status) => {
  const severityMap = {
    'pending': 'warning',
    'approved': 'info',
    'rejected': 'danger',
    'completed': 'success'
  }
  return severityMap[status] || 'secondary'
}

// 查看售后详情
const viewAfterSaleDetail = async (afterSale) => {
  try {
    loadingAfterSaleDetail.value = true
    const response = await afterSaleService.getAfterSaleDetail(afterSale.id)
    currentAfterSale.value = response
    afterSaleDetailVisible.value = true
  } catch (error) {
    console.error('获取售后详情失败:', error)
    showError('获取失败', error.message || '无法获取售后详情')
  } finally {
    loadingAfterSaleDetail.value = false

  }
}

const approveAfterSale = (afterSaleId) => {
  confirm.require({
    message: '确定要批准此售后申请吗？',
    header: '批准确认',
    icon: 'pi pi-exclamation-triangle',
    accept: async () => {
      try {
        await afterSaleService.processAfterSale(afterSaleId, {
          action: 'approve',
          admin_note: '管理员审核通过'
        })
        showSuccess('操作成功', '售后申请已通过')
        loadAfterSales()
      } catch (error) {
        showError('操作失败', error.message || '处理售后申请失败')
      }
    }
  })
}

const rejectAfterSale = (afterSaleId) => {
  confirm.require({
    message: '确定要拒绝此售后申请吗？',
    header: '拒绝确认',
    icon: 'pi pi-exclamation-triangle',
    accept: async () => {
      try {
        await afterSaleService.processAfterSale(afterSaleId, {
          action: 'reject',
          admin_note: '管理员审核拒绝'
        })
        showSuccess('操作成功', '售后申请已拒绝')
        loadAfterSales()
      } catch (error) {
        showError('操作失败', error.message || '处理售后申请失败')
      }
    }
  })
}

const completeAfterSale = (afterSaleId) => {
  confirm.require({
    message: '确定要将此售后申请标记为已完成吗？',
    header: '完成确认',
    icon: 'pi pi-exclamation-triangle',
    accept: async () => {
      try {
        await afterSaleService.completeAfterSale(afterSaleId)
        showSuccess('操作成功', '售后处理已完成')
        loadAfterSales()
      } catch (error) {
        showError('操作失败', error.message || '完成售后处理失败')
      }
    }
  })
}
</script>

<style scoped>
.admin-container {
  padding: 1.5rem;
  max-width: 1400px;
  margin: 0 auto;
}

.admin-header {
  text-align: center;
  margin-bottom: 2rem;
}

.admin-title {
  font-size: 2.5rem;
  color: #2c3e50;
  margin-bottom: 0.5rem;
  font-weight: 600;
}

.admin-subtitle {
  color: #7f8c8d;
  font-size: 1.1rem;
  margin: 0;
}

.admin-tabs {
  margin-bottom: 1.5rem;
}

.section-title {
  font-size: 1.5rem;
  color: #2c3e50;
  margin-bottom: 1rem;
  font-weight: 600;
}

.filter-toolbar {
  display: flex;
  margin-bottom: 1rem;
  background: white;
  padding: 0.75rem;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.admin-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding: 1rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  flex-wrap: wrap;
  gap: 1rem;
}

.toolbar-left {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.toolbar-center {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
  flex: 1;
  justify-content: center;
}

.toolbar-right {
  display: flex;
  align-items: center;
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.filter-label {
  font-size: 0.9rem;
  font-weight: 500;
  color: #374151;
  white-space: nowrap;
}

.category-select {
  min-width: 140px;
}

.search-input {
  width: 200px;
}

.search-btn {
  border-top-left-radius: 0;
  border-bottom-left-radius: 0;
  margin-left: -1px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.username {
  font-weight: 500;
  color: #374151;
}

.logout-btn {
  font-size: 0.875rem;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .admin-toolbar {
    flex-direction: column;
    align-items: stretch;
  }
  
  .toolbar-center {
    justify-content: flex-start;
    order: 2;
  }
  
  .toolbar-right {
    order: 3;
    justify-content: flex-end;
  }
}

@media (max-width: 768px) {
  .filter-group {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.25rem;
  }
  
  .search-input {
    width: 100%;
    min-width: 200px;
  }
  
  .category-select {
    width: 100%;
    min-width: 140px;
  }
}

.books-table {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.book-cover {
  display: flex;
  justify-content: center;
  align-items: center;
}

.cover-image {
  width: 50px;
  height: 70px;
  object-fit: cover;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.2);
}

.no-cover {
  width: 50px;
  height: 70px;
  background: #f8f9fa;
  border: 2px dashed #dee2e6;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #6c757d;
}

.book-info {
  display: flex;
  flex-direction: column;
}

.book-title {
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 0.25rem;
}

.book-author {
  color: #7f8c8d;
  font-size: 0.9rem;
}

.price-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.original-price {
  font-weight: 600;
  color: #2c3e50;
}

.promotion-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.promotion-price {
  color: #e74c3c;
  font-weight: 600;
  font-size: 0.9rem;
}

.promotion-tag {
  font-size: 0.75rem;
}

.action-buttons {
  display: flex;
  gap: 0.5rem;
}

/* 优化后的书籍详情样式 */
.book-detail-dialog {
  .p-dialog-content {
    padding: 0;
  }
}

.book-detail {
  padding: 1.5rem;
}

.detail-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2rem;
  min-height: 500px;
}

.detail-images {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.book-gallery {
  width: 100%;
  max-width: 400px;
}

.gallery-image {
  width: 100%;
  height: 300px;
  object-fit: cover;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.gallery-thumbnail {
  width: 60px;
  height: 80px;
  object-fit: cover;
  border-radius: 4px;
  cursor: pointer;
  transition: transform 0.2s;
}

.gallery-thumbnail:hover {
  transform: scale(1.1);
}

.no-images {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 300px;
  background: #f8f9fa;
  border: 2px dashed #dee2e6;
  border-radius: 8px;
  color: #6c757d;
}

.detail-info {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.detail-info .book-title {
  font-size: 1.8rem;
  font-weight: 700;
  color: #2c3e50;
  margin: 0;
  line-height: 1.3;
}

.info-grid {
  display: grid;
  gap: 1rem;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.info-item label {
  font-weight: 600;
  color: #495057;
  min-width: 80px;
}

.price-display {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.current-price {
  font-size: 1.2rem;
  font-weight: 700;
  color: #2c3e50;
}

.promotion-price {
  font-size: 1rem;
  font-weight: 600;
  color: #e74c3c;
}

.promotion-info {
  flex-direction: column;
  align-items: flex-start;
  gap: 0.5rem;
}

.promotion-details {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.promotion-desc {
  font-size: 0.9rem;
  color: #6c757d;
}

.description-section {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.description-section label {
  font-weight: 600;
  color: #495057;
}

.description-text {
  line-height: 1.6;
  color: #6c757d;
  margin: 0;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 6px;
  border-left: 4px solid #007bff;
}

.quick-actions {
  display: flex;
  gap: 1rem;
  margin-top: auto;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .admin-toolbar {
    flex-direction: column;
    gap: 1rem;
  }
  
  .toolbar-left {
    width: 100%;
    justify-content: center;
  }
  
  .detail-content {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }
  
  .gallery-image {
    height: 250px;
  }
  
  .quick-actions {
    flex-direction: column;
  }
}

/* 订单管理样式 */
.orders-table {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-top: 1rem;
}

/* 售后管理样式 */
.after-sale-management {
  margin-top: 1rem;
}

.after-sales-table {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-top: 1rem;
}

.status-select {
  min-width: 140px;
}

/* 详情对话框样式 */
.order-detail, .after-sale-detail {
  padding: 1rem;
}

.section-title {
  font-size: 1.2rem;
  font-weight: 600;
  color: #374151;
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 2px solid #e5e7eb;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.info-item {
  display: flex;
  align-items: center;
}

.info-item label {
  font-weight: 600;
  color: #6b7280;
  min-width: 80px;
  margin-right: 0.5rem;
}

.amount {
  font-weight: 600;
  color: #059669;
  font-size: 1.1rem;
}

.address-info, .reason-content, .admin-note-content {
  background-color: #f9fafb;
  padding: 1rem;
  border-radius: 0.5rem;
  border-left: 4px solid #3b82f6;
}

.item-info {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.item-image {
  width: 60px;
  height: 60px;
  object-fit: cover;
  border-radius: 0.5rem;
}

.item-details {
  flex: 1;
}

.item-title {
  font-weight: 600;
  color: #374151;
}

.item-author {
  color: #6b7280;
  font-size: 0.9rem;
}

.order-summary {
  background-color: #f3f4f6;
  padding: 1rem;
  border-radius: 0.5rem;
}

.action-section {
  margin-top: 2rem;
  padding-top: 1rem;
  border-top: 1px solid #e5e7eb;
}

.action-buttons {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
}
</style>

