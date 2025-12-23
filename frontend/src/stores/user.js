import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login, register } from '@/api/auth'
import { getMyPermissions } from '@/api/permission'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  const permissions = ref(JSON.parse(localStorage.getItem('permissions') || '[]'))
  const roles = ref(JSON.parse(localStorage.getItem('roles') || '[]'))

  // 权限相关的计算属性
  const permissionsList = computed(() => {
    // 转换为权限码列表
    return permissions.value.map(p => p.permission_code || p)
  })

  const rolesList = computed(() => {
    return roles.value
  })

  const isAdmin = computed(() => {
    return user.value?.is_admin || false
  })

  const setToken = (newToken) => {
    token.value = newToken
    if (newToken) {
      localStorage.setItem('token', newToken)
    } else {
      localStorage.removeItem('token')
    }
  }

  const setUser = (userData) => {
    user.value = userData
    if (userData) {
      localStorage.setItem('user', JSON.stringify(userData))
    } else {
      localStorage.removeItem('user')
    }
  }

  const setPermissions = (permissionsData) => {
    permissions.value = permissionsData || []
    if (permissionsData) {
      localStorage.setItem('permissions', JSON.stringify(permissionsData))
    } else {
      localStorage.removeItem('permissions')
    }
  }

  const setRoles = (rolesData) => {
    roles.value = rolesData || []
    if (rolesData) {
      localStorage.setItem('roles', JSON.stringify(rolesData))
    } else {
      localStorage.removeItem('roles')
    }
  }

  const fetchPermissions = async () => {
    if (!token.value) return

    try {
      const res = await getMyPermissions()
      if (res.code === 200) {
        setPermissions(res.data.permissions)
        setRoles(res.data.roles)
      }
    } catch (error) {
      console.error('获取权限失败:', error)
    }
  }

  const loginAction = async (username, password) => {
    try {
      const res = await login(username, password)
      if (res.code === 200) {
        setToken(res.data.token)
        setUser(res.data.user)
        // 登录成功后获取权限
        await fetchPermissions()
        return true
      }
      return false
    } catch (error) {
      // 错误已在request拦截器中处理，这里只返回false
      return false
    }
  }

  const registerAction = async (username, password, realName) => {
    try {
      const res = await register(username, password, realName)
      return res.code === 200
    } catch (error) {
      // 错误已在request拦截器中处理，这里只返回false
      return false
    }
  }

  const logout = () => {
    setToken('')
    setUser(null)
    setPermissions([])
    setRoles([])
  }

  // 权限检查方法
  const hasPermission = (permissionCode) => {
    return permissionsList.value.includes(permissionCode)
  }

  const hasAnyPermission = (permissionCodes) => {
    return permissionCodes.some(code => permissionsList.value.includes(code))
  }

  const hasAllPermissions = (permissionCodes) => {
    return permissionCodes.every(code => permissionsList.value.includes(code))
  }

  return {
    token,
    user,
    permissions: permissionsList,
    roles: rolesList,
    isAdmin,
    setToken,
    setUser,
    setPermissions,
    setRoles,
    fetchPermissions,
    loginAction,
    registerAction,
    logout,
    hasPermission,
    hasAnyPermission,
    hasAllPermissions
  }
})

