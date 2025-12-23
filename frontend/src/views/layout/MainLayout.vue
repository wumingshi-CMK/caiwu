<template>
  <el-container class="main-container">
    <el-aside :width="isCollapse ? '64px' : '200px'" class="sidebar">
      <div class="logo">
        <span v-if="!isCollapse">财务管理系统</span>
        <span v-else>财务</span>
      </div>
      
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :collapse-transition="false"
        router
        class="sidebar-menu"
      >
        <template v-for="item in menuList" :key="item.path">
          <el-menu-item v-if="!item.children" :index="item.path">
            <el-icon><component :is="item.icon" /></el-icon>
            <template #title>{{ item.title }}</template>
          </el-menu-item>
          
          <el-sub-menu v-else :index="item.path">
            <template #title>
              <el-icon><component :is="item.icon" /></el-icon>
              <span>{{ item.title }}</span>
            </template>
            <el-menu-item
              v-for="child in item.children"
              :key="child.path"
              :index="child.path"
            >
              {{ child.title }}
            </el-menu-item>
          </el-sub-menu>
        </template>
      </el-menu>
      
      <!-- 调试信息 -->
      <div v-if="menuList.length === 0" style="color: white; padding: 20px;">
        菜单列表为空，请检查控制台
      </div>
    </el-aside>
    
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <button class="collapse-btn" @click="toggleCollapse">
            <el-icon>
              <Expand v-if="isCollapse" />
              <Fold v-else />
            </el-icon>
          </button>
        </div>
        
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-icon><User /></el-icon>
              <span>{{ userStore.user?.real_name || userStore.user?.username }}</span>
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><UserFilled /></el-icon>
                  <span style="margin-left: 8px;">个人中心</span>
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  <span style="margin-left: 8px;">退出登录</span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { Expand, Fold, User, ArrowDown, UserFilled, SwitchButton } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { useMenuStore } from '@/stores/menu'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const menuStore = useMenuStore()

// 初始化权限信息（防止页面刷新丢失权限）
onMounted(async () => {
  if (userStore.token && userStore.permissions.length === 0) {
    await userStore.fetchPermissions()
  }
})

const isCollapse = ref(false)

const activeMenu = computed(() => {
  return route.path
})

const menuList = computed(() => {
  // getMenuList 是一个 computed，在 Pinia setup store 中会自动解包
  try {
    const list = menuStore.getMenuList
    // 如果是数组，直接返回；如果是 computed ref，访问 .value
    const result = Array.isArray(list) ? list : (list?.value || list || [])
    console.log('菜单列表:', result, '数量:', result.length)
    return result
  } catch (error) {
    console.error('获取菜单列表失败:', error)
    return []
  }
})

const toggleCollapse = () => {
  isCollapse.value = !isCollapse.value
}

const handleCommand = (command) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(() => {
      userStore.logout()
      router.push('/login')
    }).catch(() => {})
  }
}
</script>

<style scoped>
.main-container {
  height: 100vh;
}

.sidebar {
  background-color: #1e293b;
  transition: width var(--transition-slow);
  overflow: hidden;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.1);
}

.logo {
  height: 64px;
  line-height: 64px;
  text-align: center;
  color: #ffffff;
  font-size: 18px;
  font-weight: 600;
  background-color: #0f172a;
  transition: var(--transition-base);
  letter-spacing: 1px;
}

.sidebar-menu {
  border: none;
  background-color: #1e293b;
  height: calc(100vh - 64px);
  overflow-y: auto;
  padding: 8px 0;
}

.sidebar-menu :deep(.el-menu) {
  background-color: #1e293b;
  border: none;
}

.sidebar-menu :deep(.el-menu-item),
.sidebar-menu :deep(.el-sub-menu__title) {
  color: #cbd5e1;
  transition: var(--transition-base);
  border-radius: 6px;
  margin: 4px 8px;
  height: 44px;
  line-height: 44px;
}

.sidebar-menu :deep(.el-menu-item:hover),
.sidebar-menu :deep(.el-sub-menu__title:hover) {
  background-color: #334155;
  color: #ffffff;
}

.sidebar-menu :deep(.el-menu-item.is-active) {
  background-color: var(--primary-color);
  color: #ffffff;
  font-weight: 500;
}

.sidebar-menu :deep(.el-sub-menu.is-active .el-sub-menu__title) {
  color: var(--primary-color);
}

.sidebar-menu :deep(.el-menu-item .el-icon),
.sidebar-menu :deep(.el-sub-menu__title .el-icon) {
  margin-right: 8px;
  font-size: 18px;
}

.header {
  background-color: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: var(--shadow-sm);
  height: 64px;
}

.header-left {
  display: flex;
  align-items: center;
}

.collapse-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border: none;
  background: transparent;
  cursor: pointer;
  border-radius: 6px;
  transition: var(--transition-base);
  color: var(--text-color-secondary);
  font-size: 18px;
}

.collapse-btn:hover {
  color: var(--primary-color);
  background-color: var(--primary-light);
}

.collapse-btn .el-icon {
  font-size: 18px;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  color: var(--text-color);
  transition: var(--transition-base);
  padding: 8px 12px;
  border-radius: 6px;
  font-weight: 500;
}

.user-info:hover {
  color: var(--primary-color);
  background-color: var(--primary-light);
}

.user-info .el-icon {
  margin-right: 8px;
  font-size: 18px;
}

.main-content {
  background-color: var(--bg-color);
  padding: 24px;
  overflow-y: auto;
}
</style>

