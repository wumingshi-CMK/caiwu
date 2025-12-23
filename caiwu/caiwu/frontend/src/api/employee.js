import request from './request'

export const getEmployeeList = () => {
  return request({
    url: '/employee/list',
    method: 'get'
  })
}

export const getEmployee = (employeeId) => {
  return request({
    url: `/employee/${employeeId}`,
    method: 'get'
  })
}

export const createEmployee = (data) => {
  return request({
    url: '/employee',
    method: 'post',
    data
  })
}

export const updateEmployee = (employeeId, data) => {
  return request({
    url: `/employee/${employeeId}`,
    method: 'put',
    data
  })
}

export const deleteEmployee = (employeeId) => {
  return request({
    url: `/employee/${employeeId}`,
    method: 'delete'
  })
}

