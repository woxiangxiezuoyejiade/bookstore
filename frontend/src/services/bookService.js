import api from '@/utils/api'

export const bookService = {
  // 获取书籍列表
  async getBooks(params = {}) {
    const response = await api.get('/books', { params })
    return response
  },

  // 获取单本书籍
  async getBook(id) {
    const response = await api.get(`/books/${id}`)
    return response.data
  },

  // 创建书籍
  async createBook(bookData) {
    const response = await api.post('/books', bookData)
    return response.data
  },

  // 更新书籍
  async updateBook(id, bookData) {
    const response = await api.put(`/books/${id}`, bookData)
    return response.data
  },

  // 删除书籍
  async deleteBook(id) {
    const response = await api.delete(`/books/${id}`)
    return response.data
  },

  // 批量删除书籍
  async batchDeleteBooks(bookIds) {
    const response = await api.delete('/books/batch', {
      data: { book_ids: bookIds }
    })
    return response.data
  },

  // 导出书籍数据
  async exportBooks() {
    try {
      const response = await api.get('/books/export', {
        responseType: 'text',  // 改为text类型
        timeout: 30000
      })
      return response
    } catch (error) {
      console.error('导出API调用失败:', error)
      throw error
    }
  }
}