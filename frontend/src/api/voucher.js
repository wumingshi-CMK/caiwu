import request from './request'

export const getVoucherList = (params) => {
  return request({
    url: '/voucher/list',
    method: 'get',
    params
  })
}

export const getVoucher = (voucherId) => {
  return request({
    url: `/voucher/${voucherId}`,
    method: 'get'
  })
}

export const createVoucher = (data) => {
  return request({
    url: '/voucher',
    method: 'post',
    data
  })
}

export const updateVoucher = (voucherId, data) => {
  return request({
    url: `/voucher/${voucherId}`,
    method: 'put',
    data
  })
}

export const deleteVoucher = (voucherId) => {
  return request({
    url: `/voucher/${voucherId}`,
    method: 'delete'
  })
}

