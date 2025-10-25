import api from '@/utils/api'

export const categoryService = {
  // 获取分类列表
  async getCategories() {
    const response = await api.get('/api/books/categories')
    return response.data
  },

  // 获取分类统计
  async getCategoryStats() {
    const response = await api.get('/api/books/stats/category')
    return response.data
  }
}