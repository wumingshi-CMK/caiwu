import request from './request'

export const getPurchaseList = (params) => {
  return request({
    url: '/purchase/list',
    method: 'get',
    params
  })
}

export const getPurchase = (purchaseId) => {
  return request({
    url: `/purchase/${purchaseId}`,
    method: 'get'
  })
}

export const createPurchase = (data) => {
  return request({
    url: '/purchase',
    method: 'post',
    data
  })
}

export const updatePurchase = (purchaseId, data) => {
  return request({
    url: `/purchase/${purchaseId}`,
    method: 'put',
    data
  })
}

export const deletePurchase = (purchaseId) => {
  return request({
    url: `/purchase/${purchaseId}`,
    method: 'delete'
  })
}

export const getPayableStatistics = () => {
  return request({
    url: '/purchase/statistics/payable',
    method: 'get'
  })
}

export const createVoucherForPurchase = (purchaseId, voucherDate) => {
  return request({
    url: `/purchase/${purchaseId}/create-voucher`,
    method: 'post',
    data: {
      voucher_date: voucherDate || new Date().toISOString().split('T')[0]
    }
  })
}

