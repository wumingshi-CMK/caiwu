import request from './request'

export const getTaxTypeList = () => {
  return request({
    url: '/tax/type/list',
    method: 'get'
  })
}

export const createTaxType = (data) => {
  return request({
    url: '/tax/type',
    method: 'post',
    data
  })
}

export const updateTaxType = (typeId, data) => {
  return request({
    url: `/tax/type/${typeId}`,
    method: 'put',
    data
  })
}

export const deleteTaxType = (typeId) => {
  return request({
    url: `/tax/type/${typeId}`,
    method: 'delete'
  })
}

export const getTaxAccrualList = (params) => {
  return request({
    url: '/tax/accrual/list',
    method: 'get',
    params
  })
}

export const getTaxAccrual = (accrualId) => {
  return request({
    url: `/tax/accrual/${accrualId}`,
    method: 'get'
  })
}

export const createTaxAccrual = (data) => {
  return request({
    url: '/tax/accrual',
    method: 'post',
    data
  })
}

export const updateTaxAccrual = (accrualId, data) => {
  return request({
    url: `/tax/accrual/${accrualId}`,
    method: 'put',
    data
  })
}

export const deleteTaxAccrual = (accrualId) => {
  return request({
    url: `/tax/accrual/${accrualId}`,
    method: 'delete'
  })
}

export const createVoucherForTaxAccrual = (accrualId, voucherDate) => {
  return request({
    url: `/tax/accrual/${accrualId}/create-voucher`,
    method: 'post',
    data: {
      voucher_date: voucherDate || new Date().toISOString().split('T')[0]
    }
  })
}

export const getTaxPayableStatistics = () => {
  return request({
    url: '/tax/statistics/payable',
    method: 'get'
  })
}

