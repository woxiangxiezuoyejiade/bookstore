import api from '@/utils/api'

export const viewingHistoryService = {
  /**
   * 添加或更新浏览历史
   * @param {number} bookId - 书籍ID
   * @returns {Promise} API响应
   */
  async addViewingHistory(bookId) {
    try {
      const response = await api.post('/viewing-history', { book_id: bookId })
      return response
    } catch (error) {
      console.error('添加浏览历史失败:', error)
      throw error
    }
  },

  /**
   * 获取用户浏览历史列表
   * @param {number} page - 页码
   * @param {number} perPage - 每页数量
   * @returns {Promise} API响应
   */
  async getViewingHistory(page = 1, perPage = 10) {
    try {
      const response = await api.get('/viewing-history', {
        params: { page, per_page: perPage }
      })
      console.log(response)
      console.log(response.viewing_history)
      return response
    } catch (error) {
      console.error('获取浏览历史失败:', error)
      throw error
    }
  },

  /**
   * 删除指定的浏览历史记录
   * @param {number} historyId - 浏览历史ID
   * @returns {Promise} API响应
   */
  async deleteViewingHistory(historyId) {
    try {
      const response = await api.delete(`/viewing-history/${historyId}`)
      return response
    } catch (error) {
      console.error('删除浏览历史失败:', error)
      throw error
    }
  },

  /**
   * 清空用户的所有浏览历史
   * @returns {Promise} API响应
   */
  async clearViewingHistory() {
    try {
      const response = await api.delete('/viewing-history/clear')
      return response
    } catch (error) {
      console.error('清空浏览历史失败:', error)
      throw error
    }
  },

  /**
   * 获取图书分类统计
   * @returns {Promise} API响应
   */
  async getCategoryStats() {
    try {
      const response = await api.get('/viewing-history/stats/category')
      console.log('分类统计响应:', response)
      return response
    } catch (error) {
      console.error('获取分类统计失败:', error)
      throw error
    }
  },

  /**
   * 获取每日浏览量统计
   * @returns {Promise} API响应
   */
  async getDailyStats() {
    try {
      const response = await api.get('/viewing-history/stats/daily')
      console.log('每日统计响应:', response)
      return response
    } catch (error) {
      console.error('获取每日统计失败:', error)
      throw error
    }
  },

  /**
   * 获取浏览时间分布统计
   * @returns {Promise} API响应
   */
  async getTimeDistributionStats() {
    try {
      const response = await api.get('/viewing-history/stats/time-distribution')
      console.log('时间分布统计响应:', response)
      return response
    } catch (error) {
      console.error('获取时间分布统计失败:', error)
      throw error
    }
  },

  /**
   * 获取热门图书排行统计
   * @param {number} limit - 限制数量，默认10
   * @returns {Promise} API响应
   */
  async getPopularBooksStats(limit = 10) {
    try {
      const response = await api.get('/viewing-history/stats/popular-books', {
        params: { limit }
      })
      console.log('热门图书统计响应:', response)
      return response
    } catch (error) {
      console.error('获取热门图书统计失败:', error)
      throw error
    }
  }
}

export default viewingHistoryService