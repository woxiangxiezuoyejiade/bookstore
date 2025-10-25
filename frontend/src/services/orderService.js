import api from '../utils/api'

const orderService = {
  // 创建订单预览（不实际创建订单）
  createOrderPreview(orderData) {
    return api.post('/orders/preview', orderData)
  },

  // 确认创建订单
  createOrder(orderData) {
    return api.post('/orders', orderData)
  },

  // 获取订单列表
  getOrders(params = {}) {
    return api.get('/orders', { params })
  },

  // 获取订单详情
  getOrderDetail(orderId) {
    return api.get(`/orders/${orderId}`)
  },

  // 取消订单
  cancelOrder(orderId) {
    return api.put(`/orders/${orderId}/cancel`)
  }
}

export default orderService