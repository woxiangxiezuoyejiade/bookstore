import api from '../utils/api'

const addressService = {
  // 获取地址列表
  getAddresses() {
    return api.get('/addresses')
  },

  // 添加地址
  addAddress(addressData) {
    return api.post('/addresses', addressData)
  },

  // 更新地址
  updateAddress(addressId, addressData) {
    return api.put(`/addresses/${addressId}`, addressData)
  },

  // 删除地址
  deleteAddress(addressId) {
    return api.delete(`/addresses/${addressId}`)
  },

  // 设置默认地址
  setDefaultAddress(addressId) {
    return api.put(`/addresses/${addressId}/set-default`)
  }
}

export default addressService