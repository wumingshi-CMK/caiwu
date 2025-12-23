import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import router from './router'
import App from './App.vue'
import './style.css'

// 添加全局错误处理
window.addEventListener('error', (event) => {
  console.error('全局错误:', event.error)
})

window.addEventListener('unhandledrejection', (event) => {
  console.error('未处理的Promise拒绝:', event.reason)
})

try {
  const app = createApp(App)
  const pinia = createPinia()

  // 注册所有图标
  for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
    app.component(key, component)
  }

  app.use(pinia)
  app.use(router)
  app.use(ElementPlus, {
    locale: zhCn
  })

  // 添加错误处理
  app.config.errorHandler = (err, instance, info) => {
    console.error('Vue错误:', err, info)
  }

  // 确保DOM加载完成后再挂载
  const appElement = document.getElementById('app')
  if (appElement) {
    app.mount('#app')
    console.log('应用已成功挂载')
  } else {
    console.error('找不到 #app 元素')
  }
} catch (error) {
  console.error('应用初始化失败:', error)
  document.body.innerHTML = `
    <div style="padding: 20px; color: red;">
      <h1>应用初始化失败</h1>
      <p>错误信息: ${error.message}</p>
      <p>请检查浏览器控制台获取更多信息</p>
    </div>
  `
}
