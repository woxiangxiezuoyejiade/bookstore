<template>
  <div class="viewing-history-container">
    <!-- 页面标题 -->
    <div class="page-header">
      <h1 class="page-title">浏览历史</h1>
      <div class="header-actions">
        <!-- 视图切换开关 -->
        <div class="view-toggle">
          <button 
            @click="currentView = 'table'" 
            :class="['toggle-btn', { active: currentView === 'table' }]"
          >
            <span class="btn-icon">📋</span>
            <span class="btn-text">表格视图</span>
          </button>
          <button 
            @click="currentView = 'charts'" 
            :class="['toggle-btn', { active: currentView === 'charts' }]"
          >
            <span class="btn-icon">📊</span>
            <span class="btn-text">图表视图</span>
          </button>
        </div>
        <button 
          @click="clearAllHistory" 
          class="clear-btn"
          :disabled="viewingHistory.length === 0"
        >
          <span class="btn-icon">🗑️</span>
          <span class="btn-text">清空历史</span>
        </button>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>

    <!-- 空状态 -->
    <div v-else-if="viewingHistory.length === 0" class="empty-state">
      <div class="empty-icon">📚</div>
      <h3>暂无浏览历史</h3>
      <p>您还没有浏览过任何书籍</p>
      <router-link to="/" class="browse-books-btn">
        去浏览书籍
      </router-link>
    </div>

    <!-- 浏览历史表格 -->
    <div v-else-if="currentView === 'table'" class="history-table-container">
      <table class="history-table">
        <thead>
          <tr>
            <th>封面</th>
            <th>书籍信息</th>
            <th>价格</th>
            <th>浏览时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="history in viewingHistory" :key="history.id" class="history-row">
            <!-- 书籍封面 -->
            <td class="book-cover-cell">
              <img 
                :src="history.book.image_url || '/placeholder-book.jpg'" 
                :alt="history.book.title"
                class="book-cover"
                @error="handleImageError"
              />
            </td>
            
            <!-- 书籍信息 -->
            <td class="book-info-cell">
              <div class="book-info">
                <h3 class="book-title">{{ history.book.title }}</h3>
                <p class="book-author">作者：{{ history.book.author }}</p>
                <p class="book-category">分类：{{ history.book.category }}</p>
                <div v-if="history.book.current_promotion" class="promotion-info">
                  <span class="promotion-badge" :class="getPromotionClass(history.book.promotion_type)">
                    {{ getPromotionLabel(history.book.promotion_type) }}
                  </span>
                </div>
              </div>
            </td>
            
            <!-- 价格 -->
            <td class="price-cell">
              <div class="price-info">
                <span 
                  v-if="history.book.current_promotion" 
                  class="promotion-price"
                >
                  ¥{{ history.book.promotion_price }}
                </span>
                <span 
                  class="original-price" 
                  :class="{ 'strikethrough': history.book.current_promotion }"
                >
                  ¥{{ history.book.price }}
                </span>
              </div>
            </td>
            
            <!-- 浏览时间 -->
            <td class="time-cell">
              <div class="time-info">
                <span class="view-time">{{ formatTime(history.viewed_at) }}</span>
                <span class="relative-time">{{ getRelativeTime(history.viewed_at) }}</span>
              </div>
            </td>
            
            <!-- 操作 -->
            <td class="actions-cell">
              <div class="action-buttons">
                <button 
                  @click="viewBookDetail(history.book)" 
                  class="view-detail-btn"
                >
                  查看详情
                </button>
                <button 
                  @click="deleteHistory(history.id)" 
                  class="delete-btn"
                >
                  删除
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 图表视图 -->
    <div v-else-if="currentView === 'charts'" class="charts-container">
      <div v-if="statsLoading" class="loading-container">
        <div class="loading-spinner"></div>
        <p>加载统计数据中...</p>
      </div>
      <div v-else class="charts-grid">
        <!-- 图书分类占比饼图 -->
        <div class="chart-card">
          <h3 class="chart-title">图书分类占比</h3>
          <div class="chart-wrapper">
            <canvas ref="categoryChart" width="400" height="300"></canvas>
          </div>
        </div>
        
        <!-- 每日浏览量柱状图 -->
        <div class="chart-card">
          <h3 class="chart-title">最近7天浏览量</h3>
          <div class="chart-wrapper">
            <canvas ref="dailyChart" width="400" height="300"></canvas>
          </div>
        </div>
        
        <!-- 浏览时间分布图 -->
        <div class="chart-card">
          <h3 class="chart-title">浏览时间分布</h3>
          <div class="chart-wrapper">
            <canvas ref="timeChart" width="400" height="300"></canvas>
          </div>
        </div>
        
        <!-- 热门图书排行 -->
        <div class="chart-card">
          <h3 class="chart-title">热门图书排行</h3>
          <div class="chart-wrapper">
            <canvas ref="popularChart" width="400" height="300"></canvas>
          </div>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <div v-if="currentView === 'table' && pagination.pages > 1" class="pagination-container">
      <div class="pagination">
        <button 
          @click="changePage(pagination.page - 1)"
          :disabled="!pagination.has_prev"
          class="page-btn"
        >
          上一页
        </button>
        
        <span class="page-info">
          第 {{ pagination.page }} 页，共 {{ pagination.pages }} 页
        </span>
        
        <button 
          @click="changePage(pagination.page + 1)"
          :disabled="!pagination.has_next"
          class="page-btn"
        >
          下一页
        </button>
      </div>
    </div>
    
    <!-- 书籍详情弹窗 -->
    <BookDetail 
      :book="selectedBook"
      :visible="showBookDetail"
      @update:visible="showBookDetail = $event"
    />
  </div>
</template>

<script>
import { viewingHistoryService } from '@/services/viewingHistoryService'
import BookDetail from '@/components/BookDetail.vue'
import {
  Chart,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
  LineElement,
  PointElement,
  PieController,
  DoughnutController,
  BarController,
  LineController
} from 'chart.js'

// 注册Chart.js组件
Chart.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
  LineElement,
  PointElement,
  PieController,
  DoughnutController,
  BarController,
  LineController
)

export default {
  name: 'ViewingHistory',
  components: {
    BookDetail
  },
  data() {
    return {
      viewingHistory: [],
      loading: false,
      selectedBook: null,
      showBookDetail: false,
      currentView: 'table', // 'table' 或 'charts'
      statsLoading: false,
      charts: {
        category: null,
        daily: null,
        time: null,
        popular: null
      },
      statsData: {
        categoryStats: [],
        dailyStats: [],
        timeDistribution: [],
        popularBooks: []
      },
      pagination: {
        page: 1,
        pages: 1,
        per_page: 10,
        total: 0,
        has_next: false,
        has_prev: false
      }
    }
  },
  mounted() {
    this.fetchViewingHistory()
  },
  watch: {
    currentView(newView) {
      if (newView === 'charts') {
        this.fetchStatsData()
      }
    }
  },
  methods: {
    async fetchViewingHistory(page = 1) {
      this.loading = true
      try {
        const response = await viewingHistoryService.getViewingHistory(page, 10)
        this.viewingHistory = response.viewing_history
        this.pagination = response.pagination
      } catch (error) {
        console.error('获取浏览历史失败:', error)
        this.$message.error('获取浏览历史失败')
      } finally {
        this.loading = false
      }
    },
    
    async deleteHistory(historyId) {
      if (!confirm('确定要删除这条浏览历史吗？')) {
        return
      }
      
      try {
        await viewingHistoryService.deleteViewingHistory(historyId)
        // 从本地数组中移除对应项，实现实时更新
        this.viewingHistory = this.viewingHistory.filter(item => item.id !== historyId)
        // 更新分页信息
        this.pagination.total = Math.max(0, this.pagination.total - 1)
        // 如果当前页没有数据且不是第一页，则跳转到上一页
        if (this.viewingHistory.length === 0 && this.pagination.page > 1) {
          this.fetchViewingHistory(this.pagination.page - 1)
        }
        this.$message?.success('删除成功')
      } catch (error) {
        console.error('删除浏览历史失败:', error)
        this.$message?.error('删除失败')
      }
    },
    
    async clearAllHistory() {
      if (!confirm('确定要清空所有浏览历史吗？此操作不可恢复。')) {
        return
      }
      
      try {
        await viewingHistoryService.clearViewingHistory()
        this.$message.success('清空成功')
        this.viewingHistory = []
        this.pagination = {
          page: 1,
          pages: 1,
          per_page: 10,
          total: 0,
          has_next: false,
          has_prev: false
        }
      } catch (error) {
        console.error('清空浏览历史失败:', error)
        this.$message.error('清空失败')
      }
    },
    
    changePage(page) {
      if (page >= 1 && page <= this.pagination.pages) {
        this.fetchViewingHistory(page)
      }
    },
    
    viewBookDetail(book) {
      this.selectedBook = book
      this.showBookDetail = true
    },
    
    formatTime(timeStr) {
      if (!timeStr) return ''
      const date = new Date(timeStr)
      return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    },
    
    getRelativeTime(timeStr) {
      if (!timeStr) return ''
      const now = new Date()
      const viewTime = new Date(timeStr)
      const diffMs = now - viewTime
      const diffMins = Math.floor(diffMs / (1000 * 60))
      const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
      const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24))
      
      if (diffMins < 1) return '刚刚'
      if (diffMins < 60) return `${diffMins}分钟前`
      if (diffHours < 24) return `${diffHours}小时前`
      if (diffDays < 30) return `${diffDays}天前`
      return '很久以前'
    },
    
    getPromotionLabel(promotionType) {
      switch (promotionType) {
        case 'discount':
          return '折扣'
        case 'special_price':
          return '特价'
        default:
          return '促销'
      }
    },
    
    getPromotionClass(promotionType) {
      switch (promotionType) {
        case 'discount':
          return 'discount-badge'
        case 'special_price':
          return 'special-price-badge'
        default:
          return 'promotion-badge'
      }
    },
    
    handleImageError(event) {
      event.target.src = '/placeholder-book.jpg'
    },

    // 获取统计数据
    async fetchStatsData() {
      this.statsLoading = true
      try {
        console.log('开始获取统计数据')
        const [categoryResponse, dailyResponse, timeResponse, popularResponse] = await Promise.all([
          viewingHistoryService.getCategoryStats(),
          viewingHistoryService.getDailyStats(),
          viewingHistoryService.getTimeDistributionStats(),
          viewingHistoryService.getPopularBooksStats()
        ])
        
        console.log('API响应数据:')
        console.log('分类响应:', categoryResponse)
        console.log('每日响应:', dailyResponse)
        console.log('时间响应:', timeResponse)
        console.log('热门响应:', popularResponse)
        
        this.statsData.categoryStats = categoryResponse.category_stats
        this.statsData.dailyStats = dailyResponse.daily_stats
        this.statsData.timeDistribution = timeResponse.time_distribution
        this.statsData.popularBooks = popularResponse.popular_books
        
        console.log('赋值后的statsData:', this.statsData)
        
        // 等待DOM更新后渲染图表
        this.$nextTick(() => {
          console.log('开始渲染图表')
          // 再次确保DOM完全更新
          setTimeout(() => {
            this.renderCharts()
          }, 100)
        })
      } catch (error) {
        console.error('获取统计数据失败:', error)
        this.$message?.error('获取统计数据失败')
      } finally {
        this.statsLoading = false
      }
    },

    // 渲染所有图表
    renderCharts() {
      this.renderCategoryChart()
      this.renderDailyChart()
      this.renderTimeChart()
      this.renderPopularChart()
    },

    // 渲染分类占比饼图
    renderCategoryChart() {
      console.log('开始渲染分类图表')
      console.log('分类数据:', this.statsData.categoryStats)
      console.log('当前视图:', this.currentView)
      console.log('Canvas元素:', this.$refs.categoryChart)
      
      if (this.charts.category) {
        this.charts.category.destroy()
      }
      
      // 确保在图表视图下才渲染
      if (this.currentView !== 'charts') {
        console.log('不在图表视图，跳过渲染')
        return
      }
      
      const canvas = this.$refs.categoryChart
      if (!canvas) {
        console.log('Canvas元素未找到')
        return
      }
      
      const ctx = canvas.getContext('2d')
      console.log('Canvas context:', ctx)
      console.log('数据长度:', this.statsData.categoryStats?.length)
      
      if (!ctx || !this.statsData.categoryStats?.length) {
        console.log('无法渲染分类图表: ctx或数据为空')
        return
      }
      
      const colors = ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40']
      
      this.charts.category = new Chart(ctx, {
        type: 'pie',
        data: {
          labels: this.statsData.categoryStats.map(item => item.category),
          datasets: [{
            data: this.statsData.categoryStats.map(item => item.count),
            backgroundColor: colors.slice(0, this.statsData.categoryStats.length),
            borderWidth: 2,
            borderColor: '#fff'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'bottom'
            },
            tooltip: {
              callbacks: {
                label: function(context) {
                  const total = context.dataset.data.reduce((a, b) => a + b, 0)
                  const percentage = ((context.parsed / total) * 100).toFixed(1)
                  return `${context.label}: ${context.parsed} (${percentage}%)`
                }
              }
            }
          }
        }
      })
    },

    // 渲染每日浏览量柱状图
    renderDailyChart() {
      if (this.charts.daily) {
        this.charts.daily.destroy()
      }
      
      const ctx = this.$refs.dailyChart?.getContext('2d')
      if (!ctx || !this.statsData.dailyStats.length) return
      
      this.charts.daily = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: this.statsData.dailyStats.map(item => {
            const date = new Date(item.date)
            return `${date.getMonth() + 1}/${date.getDate()}`
          }),
          datasets: [{
            label: '浏览量',
            data: this.statsData.dailyStats.map(item => item.count),
            backgroundColor: '#36A2EB',
            borderColor: '#36A2EB',
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              beginAtZero: true,
              ticks: {
                stepSize: 1
              }
            }
          },
          plugins: {
            legend: {
              display: false
            }
          }
        }
      })
    },

    // 渲染时间分布图
    renderTimeChart() {
      if (this.charts.time) {
        this.charts.time.destroy()
      }
      
      const ctx = this.$refs.timeChart?.getContext('2d')
      if (!ctx || !this.statsData.timeDistribution.length) return
      
      this.charts.time = new Chart(ctx, {
        type: 'line',
        data: {
          labels: this.statsData.timeDistribution.map(item => `${item.hour}:00`),
          datasets: [{
            label: '浏览次数',
            data: this.statsData.timeDistribution.map(item => item.count),
            borderColor: '#FF6384',
            backgroundColor: 'rgba(255, 99, 132, 0.1)',
            fill: true,
            tension: 0.4
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              beginAtZero: true,
              ticks: {
                stepSize: 1
              }
            }
          },
          plugins: {
            legend: {
              display: false
            }
          }
        }
      })
    },

    // 渲染热门图书排行
    renderPopularChart() {
      if (this.charts.popular) {
        this.charts.popular.destroy()
      }
      
      const ctx = this.$refs.popularChart?.getContext('2d')
      if (!ctx || !this.statsData.popularBooks.length) return
      
      // 为不同排名设置不同颜色
      const getBarColors = (dataLength) => {
        const colors = []
        for (let i = 0; i < dataLength; i++) {
          if (i < 3) {
            // 前三名使用金色系
            colors.push(['#FFD700', '#FFA500', '#FF8C00'][i])
          } else {
            // 后几名使用蓝色系
            colors.push('#4A90E2')
          }
        }
        return colors
      }
      
      this.charts.popular = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: this.statsData.popularBooks.map(item => 
            item.book.title.length > 10 ? item.book.title.substring(0, 10) + '...' : item.book.title
          ),
          datasets: [{
            label: '浏览次数',
            data: this.statsData.popularBooks.map(item => item.view_count),
            backgroundColor: getBarColors(this.statsData.popularBooks.length),
            borderColor: getBarColors(this.statsData.popularBooks.length),
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          indexAxis: 'y',
          scales: {
            x: {
              beginAtZero: true,
              ticks: {
                stepSize: 1
              }
            }
          },
          plugins: {
            legend: {
              display: false
            },
            tooltip: {
              callbacks: {
                title: function(context) {
                  const index = context[0].dataIndex
                  return this.statsData.popularBooks[index]?.book.title || ''
                }.bind(this)
              }
            }
          }
        }
      })
    }
  },
  
  beforeUnmount() {
    // 销毁图表实例
    Object.values(this.charts).forEach(chart => {
      if (chart) {
        chart.destroy()
      }
    })
  }
}
</script>

<style scoped>
.viewing-history-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding: 20px 0;
  border-bottom: 2px solid #e0e0e0;
  flex-wrap: wrap;
  gap: 15px;
}

.page-title {
  font-size: 2rem;
  font-weight: bold;
  color: #333;
  margin: 0;
  flex-shrink: 0;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 20px;
  flex-wrap: wrap;
}

.view-toggle {
  display: flex;
  background: #f8f9fa;
  border-radius: 10px;
  padding: 4px;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.1);
  gap: 2px;
}

.toggle-btn {
  background: transparent;
  color: #666;
  border: none;
  padding: 10px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 120px;
  justify-content: center;
  position: relative;
}

.toggle-btn:hover {
  background: rgba(52, 152, 219, 0.1);
  color: #3498db;
}

.toggle-btn.active {
  background: linear-gradient(135deg, #3498db, #2980b9);
  color: white;
  box-shadow: 0 2px 8px rgba(52, 152, 219, 0.3);
  transform: translateY(-1px);
}

.clear-btn {
  background: linear-gradient(135deg, #ff6b6b, #ee5a52);
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 120px;
  justify-content: center;
}

.clear-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 107, 107, 0.3);
}

.clear-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
  transform: none;
}

.btn-icon {
  font-size: 1.1em;
  display: inline-block;
}

.btn-text {
  font-size: 0.9em;
  font-weight: 500;
}

.charts-container {
  margin-top: 20px;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 30px;
  margin-top: 20px;
}

.chart-card {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border: 1px solid #e0e0e0;
  transition: all 0.3s ease;
}

.chart-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.chart-title {
  font-size: 1.2rem;
  font-weight: 600;
  color: #333;
  margin-bottom: 20px;
  text-align: center;
  border-bottom: 2px solid #f0f0f0;
  padding-bottom: 10px;
}

.chart-wrapper {
  position: relative;
  height: 300px;
  width: 100%;
}

.chart-wrapper canvas {
  max-width: 100%;
  max-height: 100%;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    align-items: stretch;
    gap: 20px;
  }
  
  .page-title {
    text-align: center;
    font-size: 1.5rem;
  }
  
  .header-actions {
    justify-content: center;
    gap: 15px;
  }
  
  .view-toggle {
    flex: 1;
    max-width: 280px;
  }
  
  .toggle-btn {
    min-width: 100px;
    padding: 8px 12px;
  }
  
  .clear-btn {
    min-width: 100px;
    padding: 8px 16px;
  }
  
  .btn-text {
    font-size: 0.8em;
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
    gap: 20px;
  }
  
  .chart-card {
    padding: 20px;
  }
  
  .chart-wrapper {
    height: 250px;
  }
}

@media (max-width: 480px) {
  .page-header {
    padding: 15px 0;
  }
  
  .header-actions {
    flex-direction: column;
    width: 100%;
  }
  
  .view-toggle {
    width: 100%;
    max-width: none;
  }
  
  .toggle-btn {
    flex: 1;
  }
  
  .clear-btn {
    width: 100%;
  }
}

.loading-container {
  text-align: center;
  padding: 60px 20px;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #007bff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.empty-state {
  text-align: center;
  padding: 80px 20px;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 20px;
}

.empty-state h3 {
  color: #666;
  margin-bottom: 10px;
}

.empty-state p {
  color: #999;
  margin-bottom: 30px;
}

.browse-books-btn {
  display: inline-block;
  background: linear-gradient(135deg, #007bff, #0056b3);
  color: white;
  text-decoration: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.browse-books-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 123, 255, 0.3);
}

.history-table-container {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.history-table {
  width: 100%;
  border-collapse: collapse;
}

.history-table th {
  background: linear-gradient(135deg, #f8f9fa, #e9ecef);
  padding: 16px;
  text-align: left;
  font-weight: 600;
  color: #495057;
  border-bottom: 2px solid #dee2e6;
}

.history-row {
  border-bottom: 1px solid #e9ecef;
  transition: background-color 0.2s ease;
}

.history-row:hover {
  background-color: #f8f9fa;
}

.history-table td {
  padding: 16px;
  vertical-align: top;
}

.book-cover-cell {
  width: 80px;
}

.book-cover {
  width: 60px;
  height: 80px;
  object-fit: cover;
  border-radius: 6px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.book-info {
  max-width: 300px;
}

.book-title {
  font-size: 1.1rem;
  font-weight: 600;
  color: #333;
  margin: 0 0 8px 0;
  line-height: 1.4;
}

.book-author,
.book-category {
  font-size: 0.9rem;
  color: #666;
  margin: 4px 0;
}

.promotion-info {
  margin-top: 8px;
}

.promotion-badge {
  display: inline-block;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: 500;
  color: white;
}

.discount-badge {
  background: linear-gradient(135deg, #28a745, #20c997);
}

.special-price-badge {
  background: linear-gradient(135deg, #ffc107, #fd7e14);
}

.price-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.promotion-price {
  font-size: 1.2rem;
  font-weight: 600;
  color: #e74c3c;
}

.original-price {
  font-size: 1rem;
  color: #666;
}

.strikethrough {
  text-decoration: line-through;
  color: #999;
}

.time-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.view-time {
  font-size: 0.9rem;
  color: #333;
}

.relative-time {
  font-size: 0.8rem;
  color: #666;
}

.action-buttons {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.view-detail-btn {
  background: linear-gradient(135deg, #007bff, #0056b3);
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.view-detail-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 123, 255, 0.3);
}

.delete-btn {
  background: linear-gradient(135deg, #dc3545, #c82333);
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.delete-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(220, 53, 69, 0.3);
}

.pagination-container {
  margin-top: 30px;
  display: flex;
  justify-content: center;
}

.pagination {
  display: flex;
  align-items: center;
  gap: 20px;
}

.page-btn {
  background: linear-gradient(135deg, #007bff, #0056b3);
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.page-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 123, 255, 0.3);
}

.page-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.page-info {
  font-weight: 500;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .viewing-history-container {
    padding: 10px;
  }
  
  .page-header {
    flex-direction: column;
    gap: 15px;
    text-align: center;
  }
  
  .history-table-container {
    overflow-x: auto;
  }
  
  .history-table {
    min-width: 800px;
  }
  
  .action-buttons {
    flex-direction: row;
  }
}
</style>