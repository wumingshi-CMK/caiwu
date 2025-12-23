import request from './request'

export const getBalanceSheet = (params) => {
  return request({
    url: '/report/balance-sheet',
    method: 'get',
    params
  })
}

export const getProfitLoss = (params) => {
  return request({
    url: '/report/profit-loss',
    method: 'get',
    params
  })
}

export const getCashFlow = (params) => {
  return request({
    url: '/report/cash-flow',
    method: 'get',
    params
  })
}

