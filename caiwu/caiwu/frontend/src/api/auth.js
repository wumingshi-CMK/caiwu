import request from './request'

export const login = (username, password) => {
  return request({
    url: '/auth/login',
    method: 'post',
    data: {
      username,
      password
    }
  })
}

export const register = (username, password, realName) => {
  return request({
    url: '/auth/register',
    method: 'post',
    data: {
      username,
      password,
      real_name: realName
    }
  })
}

