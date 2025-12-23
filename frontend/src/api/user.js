import request from './request'

// 获取用户信息
export const getUserInfo = () => {
  return request({
    url: '/auth/profile',
    method: 'GET'
  })
}

// 更新用户信息
export const updateUserInfo = (data) => {
  return request({
    url: '/auth/profile',
    method: 'PUT',
    data
  })
}

// 修改密码
export const updatePassword = (data) => {
  return request({
    url: '/auth/password',
    method: 'PUT',
    data
  })
}

