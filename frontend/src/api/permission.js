import request from './request'

export const getMyPermissions = () => {
  return request({
    url: '/permission/me/permissions',
    method: 'get'
  })
}

export const listPermissions = () => {
  return request({
    url: '/permission/permissions',
    method: 'get'
  })
}

export const listRoles = () => {
  return request({
    url: '/permission/roles',
    method: 'get'
  })
}

export const getUserRoles = (userId) => {
  return request({
    url: `/permission/users/${userId}/roles`,
    method: 'get'
  })
}

export const assignUserRoles = (userId, roleIds) => {
  return request({
    url: `/permission/users/${userId}/roles`,
    method: 'post',
    data: {
      role_ids: roleIds
    }
  })
}

export const getCompanyUsers = () => {
  return request({
    url: '/permission/users',
    method: 'get'
  })
}

export const assignPermissionsToRole = (roleId, permissionCodes) => {
  return request({
    url: `/permission/roles/${roleId}/permissions`,
    method: 'post',
    data: {
      permission_codes: permissionCodes
    }
  })
}