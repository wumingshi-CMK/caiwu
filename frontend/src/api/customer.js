import request from './request'

export const getCustomerList = () => {
  return request({
    url: '/customer/list',
    method: 'get'
  })
}

export const getCustomer = (customerId) => {
  return request({
    url: `/customer/${customerId}`,
    method: 'get'
  })
}

export const createCustomer = (data) => {
  return request({
    url: '/customer',
    method: 'post',
    data
  })
}

export const updateCustomer = (customerId, data) => {
  return request({
    url: `/customer/${customerId}`,
    method: 'put',
    data
  })
}

export const deleteCustomer = (customerId) => {
  return request({
    url: `/customer/${customerId}`,
    method: 'delete'
  })
}

