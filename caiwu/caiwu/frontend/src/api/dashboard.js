import request from './request'

export const getDashboardData = () => {
  return request({
    url: '/dashboard/statistics',
    method: 'get'
  })
}
