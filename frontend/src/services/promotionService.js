import api from '@/utils/api'

export const promotionService = {
  // 获取所有促销策略
  async getAllPromotions() {
    const response = await api.get('/promotions')
    return response.data
  },

  // 创建促销策略
  async createPromotion(promotionData) {
    const response = await api.post('/promotions', promotionData)
    return response.data
  },

  // 获取书籍的促销策略
  async getBookPromotions(bookId) {
    const response = await api.get(`/books/${bookId}/promotions`)
    return response
  },

  // 直接为图书创建促销（简化版）
  async createBookPromotion(bookId, promotionData) {
    const response = await api.post(`/books/${bookId}/promotions`, promotionData)
    return response.data
  },

  // 为书籍添加促销策略（保留兼容性）
  async addBookPromotion(bookId, promotionData) {
    return this.createBookPromotion(bookId, promotionData)
  },

  // 更新图书促销策略
  async updateBookPromotion(bookId, promotionId, promotionData) {
    const response = await api.put(`/books/${bookId}/promotions/${promotionId}`, promotionData)
    return response.data
  },

  // 停用书籍的促销策略
  async deactivateBookPromotion(bookId, promotionId) {
    const response = await api.post(`/books/${bookId}/promotions/${promotionId}/deactivate`)
    return response.data
  }
}