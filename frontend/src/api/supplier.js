import request from './request'

export const getSupplierList = () => {
  return request({
    url: '/supplier/list',
    method: 'get'
  })
}

export const getSupplier = (supplierId) => {
  return request({
    url: `/supplier/${supplierId}`,
    method: 'get'
  })
}

export const createSupplier = (data) => {
  return request({
    url: '/supplier',
    method: 'post',
    data
  })
}

export const updateSupplier = (supplierId, data) => {
  return request({
    url: `/supplier/${supplierId}`,
    method: 'put',
    data
  })
}

export const deleteSupplier = (supplierId) => {
  return request({
    url: `/supplier/${supplierId}`,
    method: 'delete'
  })
}

