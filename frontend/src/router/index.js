import { createRouter, createWebHistory } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import MainLayout from '@/views/layout/MainLayout.vue'

const routes = [
  {
    path: '/test',
    name: 'Test',
    component: () => import('@/views/Test.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: MainLayout,
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '仪表盘', permission: 'dashboard:view' }
      },
      {
        path: 'company',
        name: 'Company',
        component: () => import('@/views/Company.vue'),
        meta: { title: '企业信息', permission: 'company:view' }
      },
      {
        path: 'account-subject',
        name: 'AccountSubject',
        component: () => import('@/views/AccountSubject.vue'),
        meta: { title: '会计科目', permission: 'account_subject:view' }
      },
      {
        path: 'voucher',
        name: 'Voucher',
        component: () => import('@/views/Voucher.vue'),
        meta: { title: '凭证管理', permission: 'voucher:view' }
      },
      {
        path: 'purchase/supplier',
        name: 'Supplier',
        component: () => import('@/views/purchase/Supplier.vue'),
        meta: { title: '供应商管理', permission: 'supplier:view' }
      },
      {
        path: 'purchase/list',
        name: 'PurchaseList',
        component: () => import('@/views/purchase/PurchaseList.vue'),
        meta: { title: '采购记录', permission: 'purchase:view' }
      },
      {
        path: 'purchase/statistics',
        name: 'PurchaseStatistics',
        component: () => import('@/views/purchase/PurchaseStatistics.vue'),
        meta: { title: '应付账款', permission: 'purchase:view' }
      },
      {
        path: 'sale/customer',
        name: 'Customer',
        component: () => import('@/views/sale/Customer.vue'),
        meta: { title: '客户管理', permission: 'customer:view' }
      },
      {
        path: 'sale/list',
        name: 'SaleList',
        component: () => import('@/views/sale/SaleList.vue'),
        meta: { title: '销售记录', permission: 'sale:view' }
      },
      {
        path: 'sale/statistics',
        name: 'SaleStatistics',
        component: () => import('@/views/sale/SaleStatistics.vue'),
        meta: { title: '应收账款', permission: 'sale:view' }
      },
      {
        path: 'expense/apply',
        name: 'ExpenseApply',
        component: () => import('@/views/expense/ExpenseApply.vue'),
        meta: { title: '申请报销', permission: 'expense:create' }
      },
      {
        path: 'expense/type',
        name: 'ExpenseType',
        component: () => import('@/views/expense/ExpenseType.vue'),
        meta: { title: '费用类型', permission: 'expense:view' }
      },
      {
        path: 'expense/list',
        name: 'ExpenseList',
        component: () => import('@/views/expense/ExpenseList.vue'),
        meta: { title: '费用报销', permission: 'expense:view' }
      },
      {
        path: 'employee',
        name: 'Employee',
        component: () => import('@/views/Employee.vue'),
        meta: { title: '员工管理', permission: 'employee:view' }
      },
      {
        path: 'tax/type',
        name: 'TaxType',
        component: () => import('@/views/tax/TaxType.vue'),
        meta: { title: '税种设置', permission: 'tax:view' }
      },
      {
        path: 'tax/accrual',
        name: 'TaxAccrual',
        component: () => import('@/views/tax/TaxAccrual.vue'),
        meta: { title: '税金计提', permission: 'tax:view' }
      },
      {
        path: 'tax/statistics',
        name: 'TaxStatistics',
        component: () => import('@/views/tax/TaxStatistics.vue'),
        meta: { title: '待纳税统计', permission: 'tax:view' }
      },
      {
        path: 'report/balance-sheet',
        name: 'BalanceSheet',
        component: () => import('@/views/report/BalanceSheet.vue'),
        meta: { title: '资产负债表', permission: 'report:view:balance_sheet' }
      },
      {
        path: 'report/profit-loss',
        name: 'ProfitLoss',
        component: () => import('@/views/report/ProfitLoss.vue'),
        meta: { title: '利润表', permission: 'report:view:profit_loss' }
      },
      {
        path: 'report/cash-flow',
        name: 'CashFlow',
        component: () => import('@/views/report/CashFlow.vue'),
        meta: { title: '现金流量表', permission: 'report:view:cash_flow' }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/Profile.vue'),
        meta: { title: '个人中心' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  try {
    const userStore = useUserStore()
    const token = userStore.token || ''

    // 如果访问登录/注册页，且已登录，则跳转到仪表盘
    if ((to.path === '/login' || to.path === '/register') && token) {
      next('/dashboard')
      return
    }

    // 如果需要认证但未登录，跳转到登录页
    if (to.meta.requiresAuth !== false && !token) {
      next('/login')
      return
    }

    // 权限检查
    if (to.meta.permission && token) {
      // 企业管理员有所有权限
      if (!userStore.isAdmin && !userStore.hasPermission(to.meta.permission)) {
        // 没有权限，跳转到仪表盘并显示提示
        ElMessage.error('您没有权限访问该页面')
        next('/dashboard')
        return
      }
    }

    // 其他情况正常访问
    next()
  } catch (error) {
    console.error('路由守卫错误:', error)
    // 出错时允许访问登录页
    if (to.path === '/login' || to.path === '/register') {
      next()
    } else {
      next('/login')
    }
  }
})

export default router
