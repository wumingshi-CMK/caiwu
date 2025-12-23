import request from './request'

export const getSaleList = (params) => {
  return request({
    url: '/sale/list',
    method: 'get',
    params
  })
}

export const getSale = (saleId) => {
  return request({
    url: `/sale/${saleId}`,
    method: 'get'
  })
}

export const createSale = (data) => {
  return request({
    url: '/sale',
    method: 'post',
    data
  })
}

export const updateSale = (saleId, data) => {
  return request({
    url: `/sale/${saleId}`,
    method: 'put',
    data
  })
}

export const deleteSale = (saleId) => {
  return request({
    url: `/sale/${saleId}`,
    method: 'delete'
  })
}

export const getReceivableStatistics = () => {
  return request({
    url: '/sale/statistics/receivable',
    method: 'get'
  })
}

export const createVoucherForSale = (saleId, voucherDate) => {
  return request({
    url: `/sale/${saleId}/create-voucher`,
    method: 'post',
    data: {
      voucher_date: voucherDate || new Date().toISOString().split('T')[0]
    }
  })
}

