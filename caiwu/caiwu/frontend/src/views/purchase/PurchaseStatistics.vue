<template>
  <div class="purchase-statistics-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>应付账款统计</span>
        </div>
      </template>
      
      <el-table
        :data="tableData"
        border
        style="width: 100%"
        v-loading="loading"
        @row-click="handleRowClick"
      >
        <el-table-column prop="supplier_name" label="供应商名称" min-width="200" />
        <el-table-column prop="total_amount" label="应付金额" width="150" align="right">
          <template #default="{ row }">
            ¥{{ formatAmount(row.total_amount) }}
          </template>
        </el-table-column>
        <el-table-column prop="purchase_count" label="采购笔数" width="120" align="center" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              size="small"
              @click.stop="handleViewPurchases(row)"
            >
              查看采购记录
            </el-button>
            <el-button
              v-if="row.total_amount > 0"
              type="success"
              link
              size="small"
              @click.stop="handleBatchPay(row)"
            >
              批量支付
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="statistics-summary" v-if="tableData.length > 0">
        <el-divider />
        <div class="summary-item">
          <span>合计应付账款：</span>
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
import { getPayableStatistics, getPurchaseList, createVoucherForPurchase } from '@/api/purchase'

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
    const res = await getPayableStatistics()
    if (res.code === 200) {
      tableData.value = res.data || []
    }
  } catch (error) {
    console.error('加载应付账款统计失败:', error)
  } finally {
    loading.value = false
  }
}

const handleRowClick = (row) => {
  // 点击行时查看该供应商的采购记录
  handleViewPurchases(row)
}

const handleViewPurchases = (row) => {
  // 跳转到采购列表页面，并筛选该供应商
  if (!row.supplier_id) {
    ElMessage.warning('供应商ID不存在，无法筛选')
    return
  }
  router.push({
    path: '/purchase/list',
    query: {
      supplier_id: String(row.supplier_id) // 确保转换为字符串
    }
  })
}

const handleBatchPay = async (row) => {
  try {
    // 获取该供应商的所有待支付采购记录
    const res = await getPurchaseList({ supplier_id: row.supplier_id })
    if (res.code === 200) {
      const pendingPurchases = res.data.filter(p => !p.voucher_id)
      if (pendingPurchases.length === 0) {
        ElMessage.warning('该供应商没有待支付的采购记录')
        return
      }
      
      await ElMessageBox.confirm(
        `确定要为供应商"${row.supplier_name}"的${pendingPurchases.length}笔采购记录批量生成付款凭证吗？`,
        '批量支付确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
      
      // 批量生成付款凭证
      let successCount = 0
      let failCount = 0
      const voucherDate = new Date().toISOString().split('T')[0]
      for (const purchase of pendingPurchases) {
        try {
          const voucherRes = await createVoucherForPurchase(purchase.id, { voucher_date: voucherDate })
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
        ElMessage.success(`成功生成${successCount}笔付款凭证${failCount > 0 ? `，${failCount}笔失败` : ''}`)
        await loadData()
      } else {
        ElMessage.error('批量支付失败')
      }
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('批量支付失败:', error)
    }
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.purchase-statistics-page {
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
