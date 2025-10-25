import api from '../utils/api'

const afterSaleService = {
  // 申请售后
  applyAfterSale(data) {
    return api.post('/after-sale/apply', data)
  },

  // 获取我的售后申请
  getMyAfterSales() {
    return api.get('/after-sale/my')
  },

  // 获取售后申请详情
  getAfterSaleDetail(id) {
    return api.get(`/after-sale/${id}`)
  },

  // 管理员获取所有售后申请
  getAllAfterSales(params = {}) {
    return api.get('/admin/after-sale', { params })
  },

  // 管理员处理售后申请
  processAfterSale(id, data) {
    return api.post(`/admin/after-sale/${id}/process`, data)
  },

  // 管理员完成售后处理
  completeAfterSale(id) {
    return api.post(`/admin/after-sale/${id}/complete`)
  }
}

export default afterSaleService