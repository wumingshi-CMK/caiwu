<template>
  <div class="balance-sheet-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>资产负债表</span>
          <div class="header-actions">
            <el-select
              v-model="quickDateOption"
              placeholder="快捷选择"
              clearable
              style="width: 140px; margin-right: 10px;"
              @change="handleQuickDateChange"
            >
              <el-option
                v-for="option in dateQuickOptions"
                :key="option.value"
                :label="option.label"
                :value="option.value"
              />
            </el-select>
            <el-date-picker
              v-model="reportDate"
              type="date"
              placeholder="选择报表日期"
              value-format="YYYY-MM-DD"
              format="YYYY年MM月DD日"
              style="width: 200px; margin-right: 10px;"
              @change="handleDateChange"
            />
            <el-button type="primary" @click="loadData">查询</el-button>
            <el-button type="success" @click="handleExport">导出</el-button>
          </div>
        </div>
      </template>
      
      <div v-loading="loading">
        <el-table
          :data="tableData"
          border
          style="width: 100%"
        >
          <el-table-column prop="item_name" label="项目" min-width="200" />
          <el-table-column prop="amount" label="金额" width="200" align="right">
            <template #default="{ row }">
              ¥{{ formatAmount(row.amount) }}
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getBalanceSheet } from '@/api/report'
import { getDateQuickOptions, getDateRangeByOption } from '@/utils/dateHelper'

const loading = ref(false)
const tableData = ref([])
const reportDate = ref(new Date().toISOString().split('T')[0])
const quickDateOption = ref(null)
const dateQuickOptions = getDateQuickOptions()

const formatAmount = (amount) => {
  return Number(amount || 0).toLocaleString('zh-CN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  })
}

const loadData = async () => {
  loading.value = true
  try {
    // 资产负债表需要开始和结束日期
    const today = new Date()
    const startDate = new Date(today.getFullYear(), today.getMonth(), 1).toISOString().split('T')[0]
    const endDate = reportDate.value || today.toISOString().split('T')[0]
    
    const res = await getBalanceSheet({ start_date: startDate, end_date: endDate })
    if (res.code === 200) {
      const data = res.data
      const result = []
      
      // 资产
      if (data.assets && data.assets.length > 0) {
        result.push({ item_name: '资产', amount: '', isHeader: true })
        data.assets.forEach(item => {
          result.push({ item_name: `${item.subject_code} ${item.subject_name}`, amount: item.balance })
        })
        result.push({ item_name: '资产合计', amount: data.total_assets, isTotal: true })
      }
      
      // 负债
      if (data.liabilities && data.liabilities.length > 0) {
        result.push({ item_name: '负债', amount: '', isHeader: true })
        data.liabilities.forEach(item => {
          result.push({ item_name: `${item.subject_code} ${item.subject_name}`, amount: item.balance })
        })
        result.push({ item_name: '负债合计', amount: data.total_liabilities, isTotal: true })
      }
      
      // 权益
      if (data.equity && data.equity.length > 0) {
        result.push({ item_name: '权益', amount: '', isHeader: true })
        data.equity.forEach(item => {
          result.push({ item_name: `${item.subject_code} ${item.subject_name}`, amount: item.balance })
        })
        result.push({ item_name: '权益合计', amount: data.total_equity, isTotal: true })
      }
      
      result.push({ item_name: '负债和权益合计', amount: data.total_liabilities_equity, isTotal: true })
      
      tableData.value = result
    }
  } catch (error) {
    console.error('加载资产负债表失败:', error)
  } finally {
    loading.value = false
  }
}

const handleDateChange = () => {
  quickDateOption.value = null // 清除快捷选择
  loadData()
}

const handleQuickDateChange = (option) => {
  if (!option) return
  const range = getDateRangeByOption(option, false)
  if (range) {
    reportDate.value = range.endDate
    loadData()
  }
}

const handleExport = async () => {
  try {
    const today = new Date()
    const startDate = new Date(today.getFullYear(), today.getMonth(), 1).toISOString().split('T')[0]
    const endDate = reportDate.value || today.toISOString().split('T')[0]
    
    // 使用axios下载文件
    const { default: axios } = await import('axios')
    const { useUserStore } = await import('@/stores/user')
    const userStore = useUserStore()
    const token = userStore.token
    
    if (!token) {
      ElMessage.error('请先登录')
      return
    }
    
    const url = `/api/export/report/balance-sheet?start_date=${startDate}&end_date=${endDate}`
    const response = await axios.get(url, {
      headers: {
        'Authorization': `Bearer ${token}`
      },
      responseType: 'blob'
    })
    
    // 创建下载链接
    const blob = new Blob([response.data], { 
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' 
    })
    const downloadUrl = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = downloadUrl
    link.download = `资产负债表_${new Date().toISOString().split('T')[0]}.xlsx`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(downloadUrl)
    
    ElMessage.success('导出成功')
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败')
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.balance-sheet-page {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 18px;
  font-weight: 600;
  color: var(--text-color);
  letter-spacing: 0.3px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

:deep(.el-table) {
  transition: var(--transition-base);
  border-radius: 8px;
  overflow: hidden;
}

:deep(.el-table th) {
  background-color: var(--bg-color);
  font-weight: 600;
  color: var(--text-color);
}

:deep(.el-table__row) {
  transition: var(--transition-base);
}

:deep(.el-table__row:hover) {
  background-color: var(--primary-light);
}

:deep(.el-card__header) {
  padding: 18px 20px;
  border-bottom: 1px solid var(--border-light);
}

:deep(.el-card__body) {
  padding: 20px;
}

:deep(.el-button) {
  border-radius: 6px;
  font-weight: 500;
}
</style>
