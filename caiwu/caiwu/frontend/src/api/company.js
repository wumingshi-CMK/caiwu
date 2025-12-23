import request from './request'

export const getCompanyInfo = () => {
  return request({
    url: '/company/info',
    method: 'get'
  })
}

export const initCompany = (data) => {
  return request({
    url: '/company/init',
    method: 'post',
    data
  })
}

