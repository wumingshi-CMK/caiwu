import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import router from '@/router'

const request = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res.code !== 200) {
      // 业务错误，显示后端返回的错误信息
      const errorMessage = res.message || '请求失败'
      
      // 某些错误不需要显示提示（如企业信息未初始化）
      const silentErrors = ['企业信息未初始化']
      if (!silentErrors.some(msg => errorMessage.includes(msg))) {
        ElMessage.error(errorMessage)
      }
      
      // 401错误且不在登录页时，才跳转到登录页
      if (res.code === 401 && router.currentRoute.value.path !== '/login') {
        const userStore = useUserStore()
        userStore.logout()
        router.push('/login')
      }
      
      return Promise.reject(new Error(errorMessage))
    }
    return res
  },
  (error) => {
    // HTTP错误（如401, 404, 500等）
    let errorMessage = '网络错误'
    let shouldShowMessage = true
    
    if (error.response) {
      // 服务器返回了错误响应
      const res = error.response.data
      if (res && res.message) {
        errorMessage = res.message
        // 某些错误不需要显示提示
        const silentErrors = ['企业信息未初始化']
        if (silentErrors.some(msg => errorMessage.includes(msg))) {
          shouldShowMessage = false
        }
      } else {
        // 根据HTTP状态码显示不同提示
        switch (error.response.status) {
          case 401:
            errorMessage = '未授权，请重新登录'
            // 不在登录页时才跳转
            if (router.currentRoute.value.path !== '/login') {
              const userStore = useUserStore()
              userStore.logout()
              router.push('/login')
            }
            break
          case 403:
            errorMessage = '没有权限访问'
            break
          case 404:
            // 404错误可能是资源不存在，不一定是错误（如企业信息未初始化）
            errorMessage = '请求的资源不存在'
            shouldShowMessage = false
            break
          case 500:
            errorMessage = '服务器内部错误'
            break
          default:
            errorMessage = `请求失败 (${error.response.status})`
        }
      }
    } else if (error.request) {
      errorMessage = '网络连接失败，请检查网络'
    }
    
    if (shouldShowMessage) {
      ElMessage.error(errorMessage)
    }
    return Promise.reject(new Error(errorMessage))
  }
)

export default request

