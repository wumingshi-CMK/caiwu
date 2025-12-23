import { defineStore } from 'pinia'
import { computed } from 'vue'
import { useUserStore } from './user'
import {
  House,
  Document,
  Money,
  ShoppingCart,
  User,
  CreditCard,
  Setting,
  DataAnalysis
} from '@element-plus/icons-vue'

export const useMenuStore = defineStore('menu', () => {
  const userStore = useUserStore()

  // 所有菜单配置 - 添加权限码
  const allMenus = [
    {
      path: '/dashboard',
      title: '仪表盘',
      icon: House,
      permission: 'dashboard:view'
    },
    {
      path: '/company',
      title: '企业信息',
      icon: Setting,
      permission: 'company:view'  // 企业信息需要权限
    },
    {
      path: '/account-subject',
      title: '会计科目',
      icon: Document,
      permission: 'account_subject:view'
    },
    {
      path: '/voucher',
      title: '凭证管理',
      icon: Document,
      children: [
        {
          path: '/voucher',
          title: '凭证列表',
          permission: 'voucher:view'
        }
      ],
      permission: 'voucher:view'
    },
    {
      path: '/purchase',
      title: '采购管理',
      icon: ShoppingCart,
      children: [
        {
          path: '/purchase/supplier',
          title: '供应商管理',
          permission: 'supplier:view'
        },
        {
          path: '/purchase/list',
          title: '采购记录',
          permission: 'purchase:view'
        },
        {
          path: '/purchase/statistics',
          title: '应付账款',
          permission: 'purchase:view'
        }
      ],
      permission: 'purchase:view'  // 父菜单权限要求（任意子菜单有权限就显示）
    },
    {
      path: '/sale',
      title: '销售管理',
      icon: Money,
      children: [
        {
          path: '/sale/customer',
          title: '客户管理',
          permission: 'customer:view'
        },
        {
          path: '/sale/list',
          title: '销售记录',
          permission: 'sale:view'
        },
        {
          path: '/sale/statistics',
          title: '应收账款',
          permission: 'sale:view'
        }
      ],
      permission: 'sale:view'
    },
    {
      path: '/expense',
      title: '费用管理',
      icon: CreditCard,
      children: [
        {
          path: '/expense/apply',
          title: '申请报销',
          permission: 'expense:create'
        },
        {
          path: '/expense/type',
          title: '费用类型',
          permission: 'expense:view'
        },
        {
          path: '/expense/list',
          title: '费用报销',
          permission: 'expense:view'
        }
      ],
      permission: 'expense:view'  // 父菜单权限要求（管理员看全部）
    },
    {
      path: '/employee',
      title: '员工管理',
      icon: User,
      permission: 'employee:view'
    },
    {
      path: '/tax',
      title: '税务管理',
      icon: DataAnalysis,
      children: [
        {
          path: '/tax/type',
          title: '税种设置',
          permission: 'tax:view'
        },
        {
          path: '/tax/accrual',
          title: '税金计提',
          permission: 'tax:view'
        },
        {
          path: '/tax/statistics',
          title: '待纳税统计',
          permission: 'tax:view'
        }
      ],
      permission: 'tax:view'
    },
    {
      path: '/report',
      title: '财务报表',
      icon: Document,
      children: [
        {
          path: '/report/balance-sheet',
          title: '资产负债表',
          permission: 'report:view:balance_sheet'
        },
        {
          path: '/report/profit-loss',
          title: '利润表',
          permission: 'report:view:profit_loss'
        },
        {
          path: '/report/cash-flow',
          title: '现金流量表',
          permission: 'report:view:cash_flow'
        }
      ],
      permission: 'report:view:balance_sheet'  // 报表权限要求（任意子菜单有权限就显示）
    }
  ]

  // 根据用户权限过滤菜单
  const getMenuList = computed(() => {
    const hasPermission = userStore.hasPermission
    const isAdmin = userStore.isAdmin

    // 如果是普通用户，只显示企业信息和申请报销
    if (!isAdmin) {
      const limitedMenus = [
        {
          path: '/dashboard',
          title: '企业信息',
          icon: House,
          permission: 'company:view'  // 普通用户也需要企业信息权限
        },
        {
          path: '/expense',
          title: '费用管理',
          icon: CreditCard,
          children: [
            {
              path: '/expense/apply',
              title: '申请报销',
              permission: 'expense:create'
            }
          ],
          permission: 'expense:create'
        }
      ]

      return filterMenusByPermission(limitedMenus, hasPermission, isAdmin)
    }

    // 管理员显示完整菜单
    return filterMenusByPermission(allMenus, hasPermission, isAdmin)
  })

  // 根据权限过滤菜单
  const filterMenusByPermission = (menus, hasPermission, isAdmin) => {
    return menus.filter(menu => {
      // 企业管理员有所有权限
      if (isAdmin) {
        if (menu.children) {
          menu.children = filterMenusByPermission(menu.children, hasPermission, isAdmin)
        }
        return true
      }

      // 检查菜单权限
      if (menu.permission && !hasPermission(menu.permission)) {
        return false
      }

      // 检查子菜单权限
      if (menu.children) {
        menu.children = filterMenusByPermission(menu.children, hasPermission, isAdmin)
        // 对于父菜单权限的逻辑：
        // 1. 如果用户是管理员，只要有子菜单就显示父菜单
        // 2. 如果普通用户，检查父菜单权限或是否有可访问的子菜单
        if (!isAdmin) {
          // 如果父菜单有权限要求且用户没有权限，但子菜单不为空，仍然显示父菜单
          if (menu.permission && !hasPermission(menu.permission) && menu.children.length > 0) {
            return true // 显示父菜单，让子菜单权限控制访问
          }
          // 如果子菜单为空，隐藏父菜单
          return menu.children.length > 0
        }
        return menu.children.length > 0 || menu.permission === null
      }

      return true
    })
  }

  return {
    getMenuList
  }
})

