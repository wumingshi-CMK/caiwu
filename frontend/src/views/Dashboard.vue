<template>
  <div class="dashboard-page">
    <!-- 普通用户显示企业信息 -->
    <div v-if="!userStore.isAdmin">
      <Company />
    </div>

    <!-- 管理员显示完整的仪表盘 -->
    <div v-else>
      <!-- 统计卡片 -->
      <el-row :gutter="20" style="margin-bottom: 20px;">
        <el-col :span="6" v-for="(item, index) in cardData" :key="index">
          <el-card class="dashboard-card" :class="`card-${index}`">
            <div class="card-content">
              <div class="card-icon">
                <el-icon :size="40">
                  <component :is="item.icon" />
                </el-icon>
              </div>
              <div class="card-info">
                <div class="card-title">{{ item.title }}</div>
                <div class="card-value">
                  <span v-if="item.isAmount">¥{{ formatAmount(item.value) }}</span>
                  <span v-else>{{ formatNumber(item.value) }}<span class="card-unit" v-if="item.unit">{{ item.unit }}</span></span>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20">
      <!-- 月度收支趋势图 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="chart-header">月度收支趋势</div>
          </template>
          <v-chart
            class="chart"
            :option="incomeExpenseOption"
            :loading="chartLoading"
            autoresize
          />
        </el-card>
      </el-col>

      <!-- 最近销售记录 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="chart-header">最近销售记录</div>
          </template>
          <el-table
            :data="recentSales"
            :loading="tableLoading"
            stripe
            style="width: 100%"
            max-height="350"
          >
            <el-table-column prop="sale_date" label="销售日期" width="120">
              <template #default="{ row }">
                {{ formatDate(row.sale_date) }}
              </template>
            </el-table-column>
            <el-table-column prop="customer_name" label="客户" min-width="120" show-overflow-tooltip />
            <el-table-column prop="sale_amount" label="销售金额" width="120" align="right">
              <template #default="{ row }">
                ¥{{ formatAmount(row.sale_amount) }}
              </template>
            </el-table-column>
            <el-table-column prop="voucher_id" label="状态" width="80" align="center">
              <template #default="{ row }">
                <el-tag v-if="row.voucher_id" type="success" size="small">已收款</el-tag>
                <el-tag v-else type="warning" size="small">待收款</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
} from 'echarts/components'
import VChart from 'vue-echarts'
import { Money, ShoppingCart, Document, TrendCharts } from '@element-plus/icons-vue'
import { getDashboardData } from '@/api/dashboard'
import Company from './Company.vue'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

// 注册ECharts组件
use([
  CanvasRenderer,
  LineChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
])

const cardData = ref([
  { title: '应收账款余额', value: 0, icon: Money, isAmount: true },
  { title: '应付账款余额', value: 0, icon: ShoppingCart, isAmount: true },
  { title: '凭证数量', value: 0, icon: Document, isAmount: false, unit: '张' },
  { title: '本月收入', value: 0, icon: TrendCharts, isAmount: true }
])

const chartLoading = ref(false)
const tableLoading = ref(false)
const monthlyData = ref([])
const recentSales = ref([])

const formatAmount = (amount) => {
  return Number(amount || 0).toLocaleString('zh-CN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  })
}

const formatNumber = (num) => {
  return Number(num || 0).toLocaleString('zh-CN')
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}年${month}月${day}日`
}

// 月度收支趋势图配置
const incomeExpenseOption = computed(() => {
  const months = monthlyData.value.map(item => item.month)
  const income = monthlyData.value.map(item => item.income || 0)
  const expense = monthlyData.value.map(item => item.expense || 0)

  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      },
      formatter: (params) => {
        let result = `${params[0].axisValue}<br/>`
        params.forEach(param => {
          result += `${param.seriesName}: ¥${formatAmount(param.value)}<br/>`
        })
        return result
      }
    },
    legend: {
      data: ['收入', '支出'],
      top: '5%',
      right: '10%',
      orient: 'horizontal'
    },
    grid: {
      left: '3%',
      right: '4%',
      top: '15%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: months
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        formatter: (value) => {
          if (value >= 10000) {
            return (value / 10000).toFixed(1) + '万'
          }
          return value
        }
      }
    },
    series: [
      {
        name: '收入',
        type: 'line',
        smooth: true,
        data: income,
        itemStyle: { color: '#67c23a' },
        areaStyle: { color: 'rgba(103, 194, 58, 0.1)' }
      },
      {
        name: '支出',
        type: 'line',
        smooth: true,
        data: expense,
        itemStyle: { color: '#f56c6c' },
        areaStyle: { color: 'rgba(245, 108, 108, 0.1)' }
      }
    ]
  }
})


const loadData = async () => {
  // 只有管理员才加载仪表盘数据
  if (!userStore.isAdmin) {
    return
  }

  try {
    const res = await getDashboardData()
    if (res.code === 200 && res.data) {
      const data = res.data
      cardData.value[0].value = data.receivable_amount || 0
      cardData.value[1].value = data.payable_amount || 0
      cardData.value[2].value = data.voucher_count || 0
      cardData.value[3].value = data.monthly_income || 0

      // 加载图表数据
      if (data.monthly_data) {
        monthlyData.value = data.monthly_data
      }
      // 加载最近销售记录
      if (data.recent_sales) {
        recentSales.value = data.recent_sales
      }
    }
  } catch (error) {
    console.error('加载仪表盘数据失败:', error)
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.dashboard-page {
  padding: 0;
}

.dashboard-card {
  transition: var(--transition-base);
  cursor: pointer;
  border: 1px solid var(--border-color);
  background: var(--bg-secondary);
  overflow: hidden;
  position: relative;
}

.dashboard-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 4px;
  height: 100%;
  background: var(--primary-color);
  transform: scaleY(0);
  transition: var(--transition-base);
}

.dashboard-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
  border-color: var(--primary-color);
}

.dashboard-card:hover::before {
  transform: scaleY(1);
}

.card-content {
  display: flex;
  align-items: center;
  padding: 4px 0;
}

.card-icon {
  width: 64px;
  height: 64px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20px;
  transition: var(--transition-base);
  flex-shrink: 0;
}

.card-0 .card-icon {
  background-color: var(--primary-light);
  color: var(--primary-color);
}

.card-1 .card-icon {
  background-color: var(--warning-light);
  color: var(--warning-color);
}

.card-2 .card-icon {
  background-color: var(--success-light);
  color: var(--success-color);
}

.card-3 .card-icon {
  background-color: var(--info-light);
  color: var(--info-color);
}

.dashboard-card:hover .card-icon {
  transform: scale(1.05);
}

.card-info {
  flex: 1;
  min-width: 0;
}

.card-title {
  font-size: 14px;
  color: var(--text-color-secondary);
  margin-bottom: 10px;
  font-weight: 500;
  letter-spacing: 0.3px;
}

.card-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-color);
  line-height: 1.2;
  letter-spacing: -0.5px;
}

.card-unit {
  font-size: 16px;
  font-weight: 500;
  margin-left: 6px;
  color: var(--text-color-light);
}

.chart-header {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-color);
  letter-spacing: 0.3px;
}

.chart {
  height: 350px;
  width: 100%;
}

:deep(.el-card__header) {
  padding: 18px 20px;
  border-bottom: 1px solid var(--border-light);
}

:deep(.el-card__body) {
  padding: 20px;
}

:deep(.el-table) {
  border-radius: 8px;
}

:deep(.el-table th) {
  background-color: var(--bg-color);
  font-weight: 600;
}
</style>
