import request from './request'

export const getExpenseTypeList = () => {
  return request({
    url: '/expense/type/list',
    method: 'get'
  })
}

export const createExpenseType = (data) => {
  return request({
    url: '/expense/type',
    method: 'post',
    data
  })
}

export const updateExpenseType = (typeId, data) => {
  return request({
    url: `/expense/type/${typeId}`,
    method: 'put',
    data
  })
}

export const deleteExpenseType = (typeId) => {
  return request({
    url: `/expense/type/${typeId}`,
    method: 'delete'
  })
}

export const getExpenseList = (params) => {
  return request({
    url: '/expense/list',
    method: 'get',
    params
  })
}

export const getExpense = (expenseId) => {
  return request({
    url: `/expense/${expenseId}`,
    method: 'get'
  })
}

export const createExpense = (data) => {
  return request({
    url: '/expense',
    method: 'post',
    data
  })
}

export const updateExpense = (expenseId, data) => {
  return request({
    url: `/expense/${expenseId}`,
    method: 'put',
    data
  })
}

export const deleteExpense = (expenseId) => {
  return request({
    url: `/expense/${expenseId}`,
    method: 'delete'
  })
}

export const getPendingExpenseStatistics = () => {
  return request({
    url: '/expense/statistics/pending',
    method: 'get'
  })
}

export const batchCreateVoucherForExpenses = (data) => {
  return request({
    url: '/expense/batch-create-voucher',
    method: 'post',
    data
  })
}

export const createVoucherForExpense = (expenseId, voucherDate) => {
  return request({
    url: `/expense/${expenseId}/create-voucher`,
    method: 'post',
    data: {
      voucher_date: voucherDate || new Date().toISOString().split('T')[0]
    }
  })
}

// 获取费用类型（简化的API）
export const getExpenseTypes = () => {
  return request({
    url: '/expense/type/simple',
    method: 'get'
  })
}

// 获取当前用户的申请记录
export const getMyExpenses = () => {
  return request({
    url: '/expense/my',
    method: 'get'
  })
}

// 撤销申请
export const cancelExpense = (expenseId) => {
  return request({
    url: `/expense/${expenseId}/cancel`,
    method: 'put'
  })
}

