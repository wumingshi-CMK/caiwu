<template>
  <div class="sale-statistics-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>应收账款统计</span>
        </div>
      </template>
      
      <el-table
        :data="tableData"
        border
        style="width: 100%"
        v-loading="loading"
        @row-click="handleRowClick"
      >
        <el-table-column prop="customer_name" label="客户名称" min-width="200" />
        <el-table-column prop="total_amount" label="应收金额" width="150" align="right">
          <template #default="{ row }">
            ¥{{ formatAmount(row.total_amount) }}
          </template>
        </el-table-column>
        <el-table-column prop="sale_count" label="销售笔数" width="120" align="center" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              size="small"
              @click.stop="handleViewSales(row)"
            >
              查看销售记录
            </el-button>
            <el-button
              v-if="row.total_amount > 0"
              type="success"
              link
              size="small"
              @click.stop="handleBatchCollect(row)"
            >
              批量收款
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="statistics-summary" v-if="tableData.length > 0">
        <el-divider />
        <div class="summary-item">
          <span>合计应收账款：</span>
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
import { getReceivableStatistics, getSaleList, createVoucherForSale } from '@/api/sale'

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
    const res = await getReceivableStatistics()
    if (res.code === 200) {
      tableData.value = res.data || []
    }
  } catch (error) {
    console.error('加载应收账款统计失败:', error)
  } finally {
    loading.value = false
  }
}

const handleRowClick = (row) => {
  // 点击行时查看该客户的销售记录
  handleViewSales(row)
}

const handleViewSales = (row) => {
  // 跳转到销售列表页面，并筛选该客户
  router.push({
    path: '/sale/list',
    query: {
      customer_id: row.customer_id
    }
  })
}

const handleBatchCollect = async (row) => {
  try {
    // 获取该客户的所有待收款销售记录
    const res = await getSaleList({ customer_id: row.customer_id })
    if (res.code === 200) {
      const pendingSales = res.data.filter(s => !s.voucher_id)
      if (pendingSales.length === 0) {
        ElMessage.warning('该客户没有待收款的销售记录')
        return
      }
      
      await ElMessageBox.confirm(
        `确定要为客户"${row.customer_name}"的${pendingSales.length}笔销售记录批量生成收款凭证吗？`,
        '批量收款确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
      
      // 批量生成收款凭证
      let successCount = 0
      let failCount = 0
      const voucherDate = new Date().toISOString().split('T')[0]
      for (const sale of pendingSales) {
        try {
          const voucherRes = await createVoucherForSale(sale.id, voucherDate)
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
        ElMessage.success(`成功生成${successCount}笔收款凭证${failCount > 0 ? `，${failCount}笔失败` : ''}`)
        await loadData()
      } else {
        ElMessage.error('批量收款失败')
      }
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('批量收款失败:', error)
    }
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.sale-statistics-page {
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
