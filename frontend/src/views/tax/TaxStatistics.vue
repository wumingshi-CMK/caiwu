<template>
  <div class="tax-statistics-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>待纳税统计</span>
        </div>
      </template>
      
      <el-table
        :data="tableData"
        border
        style="width: 100%"
        v-loading="loading"
        @row-click="handleRowClick"
      >
        <el-table-column prop="tax_name" label="税种名称" min-width="200" />
        <el-table-column prop="total_amount" label="待纳税金额" width="150" align="right">
          <template #default="{ row }">
            ¥{{ formatAmount(row.total_amount) }}
          </template>
        </el-table-column>
        <el-table-column prop="accrual_count" label="计提笔数" width="120" align="center" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              size="small"
              @click.stop="handleViewAccruals(row)"
            >
              查看计提记录
            </el-button>
            <el-button
              v-if="row.total_amount > 0"
              type="success"
              link
              size="small"
              @click.stop="handleBatchPay(row)"
            >
              批量纳税
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="statistics-summary" v-if="tableData.length > 0">
        <el-divider />
        <div class="summary-item">
          <span>合计待纳税金额：</span>
          <strong>¥{{ formatAmount(totalAmount) }}</strong>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getTaxPayableStatistics, getTaxAccrualList, createVoucherForTaxAccrual } from '@/api/tax'

const router = useRouter()
const loading = ref(false)
const tableData = ref([])

const totalAmount = computed(() => {
  return tableData.value.reduce((sum, item) => sum + (parseFloat(item.total_amount) || 0), 0)
})

const formatAmount = (amount) => {
  return Number(amount || 0).toLocaleString('zh-CN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  })
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await getTaxPayableStatistics()
    if (res.code === 200) {
      tableData.value = res.data || []
    }
  } catch (error) {
    console.error('加载待纳税统计失败:', error)
  } finally {
    loading.value = false
  }
}

const handleRowClick = (row) => {
  // 点击行时查看该税种的计提记录
  handleViewAccruals(row)
}

const handleViewAccruals = (row) => {
  // 跳转到税金计提页面，并筛选该税种
  router.push({
    path: '/tax/accrual',
    query: {
      tax_type_id: row.tax_type_id
    }
  })
}

const handleBatchPay = async (row) => {
  try {
    // 获取该税种的所有待纳税计提记录
    const res = await getTaxAccrualList({ tax_type_id: row.tax_type_id })
    if (res.code === 200) {
      const pendingAccruals = res.data.filter(a => !a.voucher_id)
      if (pendingAccruals.length === 0) {
        ElMessage.warning('该税种没有待纳税的计提记录')
        return
      }
      
      await ElMessageBox.confirm(
        `确定要为税种"${row.tax_name}"的${pendingAccruals.length}笔计提记录批量生成纳税凭证吗？`,
        '批量纳税确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
      
      // 批量生成纳税凭证
      let successCount = 0
      let failCount = 0
      const voucherDate = new Date().toISOString().split('T')[0]
      for (const accrual of pendingAccruals) {
        try {
          const voucherRes = await createVoucherForTaxAccrual(accrual.id, voucherDate)
          if (voucherRes.code === 200) {
            successCount++
          } else {
            failCount++
          }
        } catch (error) {
          failCount++
        }
      }
      
      if (successCount > 0) {
        ElMessage.success(`成功生成${successCount}笔纳税凭证${failCount > 0 ? `，${failCount}笔失败` : ''}`)
        await loadData()
      } else {
        ElMessage.error('批量纳税失败')
      }
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('批量纳税失败:', error)
    }
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.tax-statistics-page {
  padding: 0;
}

.card-header {
  font-size: 16px;
  font-weight: 600;
}

.statistics-summary {
  margin-top: 20px;
  text-align: right;
}

.summary-item {
  font-size: 16px;
}

.summary-item strong {
  font-size: 18px;
  color: #409eff;
  margin-left: 10px;
}

:deep(.el-table) {
  transition: all 0.3s ease;
}

:deep(.el-table__row:hover) {
  background-color: #f5f7fa;
}
</style>

