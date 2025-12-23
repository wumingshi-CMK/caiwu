<template>
  <div class="sale-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>销售记录</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增销售
          </el-button>
        </div>
      </template>
      
      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          value-format="YYYY-MM-DD"
          format="YYYY年MM月DD日"
          @change="handleDateChange"
          clearable
          style="width: 280px;"
        />
        <el-select
          v-model="filterCustomerId"
          placeholder="选择客户"
          clearable
          filterable
          style="width: 200px; margin-left: 10px;"
          @change="handleFilterChange"
        >
          <el-option
            v-for="customer in customerOptions"
            :key="customer.id"
            :label="customer.customer_name"
            :value="customer.id"
          />
        </el-select>
      </div>
      
      <!-- 销售列表 -->
      <el-table
        :data="tableData"
        border
        style="width: 100%; margin-top: 20px;"
        v-loading="loading"
        @row-click="handleRowClick"
      >
        <el-table-column prop="customer_name" label="客户" min-width="150" />
        <el-table-column prop="sale_date" label="销售日期" width="150">
          <template #default="{ row }">
            {{ formatDate(row.sale_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="sale_amount" label="销售金额" width="150" align="right">
          <template #default="{ row }">
            ¥{{ formatAmount(row.sale_amount) }}
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="200" show-overflow-tooltip />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.voucher_id ? 'success' : 'warning'">
              {{ row.voucher_id ? '已收款' : '待收款' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-button
              type="info"
              link
              size="small"
              @click.stop="handleViewDetail(row)"
            >
              查看
            </el-button>
            <el-button
              v-if="!row.voucher_id"
              type="success"
              link
              size="small"
              @click.stop="handleCreateVoucher(row)"
            >
              生成收款凭证
            </el-button>
            <el-button
              type="primary"
              link
              size="small"
              @click.stop="handleEdit(row)"
            >
              编辑
            </el-button>
            <el-button
              type="danger"
              link
              size="small"
              @click.stop="handleDelete(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      @close="handleDialogClose"
    >
      <el-form
        ref="dialogFormRef"
        :model="dialogForm"
        :rules="dialogRules"
        label-width="120px"
      >
        <el-form-item label="客户" prop="customer_id">
          <el-select
            v-model="dialogForm.customer_id"
            placeholder="请选择客户"
            style="width: 100%"
            filterable
          >
            <el-option
              v-for="customer in customerOptions"
              :key="customer.id"
              :label="customer.customer_name"
              :value="customer.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="销售日期" prop="sale_date">
          <el-date-picker
            v-model="dialogForm.sale_date"
            type="date"
            placeholder="选择销售日期"
            value-format="YYYY-MM-DD"
            format="YYYY年MM月DD日"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="销售金额" prop="sale_amount">
          <el-input-number
            v-model="dialogForm.sale_amount"
            :precision="2"
            :min="0"
            :step="0.01"
            style="width: 100%"
            placeholder="请输入销售金额"
          />
        </el-form-item>
        
        <el-form-item label="应收账款科目" prop="receivable_subject_id">
          <el-select
            v-model="dialogForm.receivable_subject_id"
            placeholder="请选择应收账款科目"
            style="width: 100%"
            filterable
          >
            <el-option
              v-for="subject in subjectOptions"
              :key="subject.id"
              :label="`${subject.subject_code} - ${subject.subject_name}`"
              :value="subject.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="备注" prop="remark">
          <el-input
            v-model="dialogForm.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入备注"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleDialogSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import {
  getSaleList,
  createSale,
  updateSale,
  deleteSale,
  createVoucherForSale
} from '@/api/sale'
import { getCustomerList } from '@/api/customer'
import { getSubjectList } from '@/api/accountSubject'

const loading = ref(false)
const tableData = ref([])
const dateRange = ref(null)
const filterCustomerId = ref(null)
const customerOptions = ref([])
const subjectOptions = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const dialogFormRef = ref(null)
const currentEditId = ref(null)

const dialogTitle = computed(() => {
  return isEdit.value ? '编辑销售记录' : '新增销售记录'
})

const dialogForm = reactive({
  customer_id: null,
  sale_date: '',
  sale_amount: 0,
  receivable_subject_id: null,
  remark: ''
})

const dialogRules = {
  customer_id: [
    { required: true, message: '请选择客户', trigger: 'change' }
  ],
  sale_date: [
    { required: true, message: '请选择销售日期', trigger: 'change' }
  ],
  sale_amount: [
    { required: true, message: '请输入销售金额', trigger: 'blur' },
    { type: 'number', min: 0.01, message: '销售金额必须大于0', trigger: 'blur' }
  ],
  receivable_subject_id: [
    { required: true, message: '请选择应收账款科目', trigger: 'change' }
  ]
}

const formatAmount = (amount) => {
  return Number(amount || 0).toLocaleString('zh-CN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  })
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}年${month}月${day}日`
}

const loadData = async () => {
  loading.value = true
  try {
    const params = {}
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    // 支持从路由参数中获取客户ID（用于应收账款统计页面跳转）
    const route = useRoute()
    const customerIdFromRoute = route.query.customer_id
    if (customerIdFromRoute) {
      params.customer_id = customerIdFromRoute
      filterCustomerId.value = parseInt(customerIdFromRoute)
    } else if (filterCustomerId.value) {
      params.customer_id = filterCustomerId.value
    }
    const res = await getSaleList(params)
    if (res.code === 200) {
      tableData.value = res.data || []
    }
  } catch (error) {
    console.error('加载销售列表失败:', error)
  } finally {
    loading.value = false
  }
}

const loadCustomerOptions = async () => {
  try {
    const res = await getCustomerList()
    if (res.code === 200) {
      customerOptions.value = res.data || []
    }
  } catch (error) {
    console.error('加载客户选项失败:', error)
  }
}

const loadSubjectOptions = async () => {
  try {
    const res = await getSubjectList()
    if (res.code === 200) {
      // 筛选应收账款相关科目（通常科目编码包含1122或1131）
      subjectOptions.value = res.data.filter(s => 
        s.subject_code.startsWith('1122') || 
        s.subject_code.startsWith('1131') ||
        s.subject_name.includes('应收')
      ) || []
    }
  } catch (error) {
    console.error('加载科目选项失败:', error)
  }
}

const handleDateChange = () => {
  loadData()
}

const handleFilterChange = () => {
  loadData()
}

const handleAdd = () => {
  isEdit.value = false
  currentEditId.value = null
  dialogForm.customer_id = null
  dialogForm.sale_date = new Date().toISOString().split('T')[0]
  dialogForm.sale_amount = 0
  dialogForm.receivable_subject_id = null
  dialogForm.remark = ''
  dialogVisible.value = true
  loadCustomerOptions()
  loadSubjectOptions()
}

const handleRowClick = (row) => {
  // 点击行时查看详情
  handleViewDetail(row)
}

const handleViewDetail = async (row) => {
  // 可以打开详情对话框或跳转到详情页
  // 这里先打开编辑对话框查看详情
  handleEdit(row)
}

const handleEdit = async (row) => {
  isEdit.value = true
  currentEditId.value = row.id
  dialogForm.customer_id = row.customer_id
  dialogForm.sale_date = row.sale_date
  dialogForm.sale_amount = parseFloat(row.sale_amount) || 0
  dialogForm.receivable_subject_id = row.receivable_subject_id
  dialogForm.remark = row.remark || ''
  dialogVisible.value = true
  loadCustomerOptions()
  loadSubjectOptions()
}

const handleCreateVoucher = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要为销售记录"${row.customer_name}"生成收款凭证吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const voucherDate = new Date().toISOString().split('T')[0]
    const res = await createVoucherForSale(row.id, voucherDate)
    if (res.code === 200) {
      ElMessage.success('收款凭证生成成功')
      await loadData()
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('生成凭证失败:', error)
    }
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除这条销售记录吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await deleteSale(row.id)
    if (res.code === 200) {
      ElMessage.success('删除成功')
      await loadData()
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}

const handleDialogSubmit = async () => {
  if (!dialogFormRef.value) return
  
  await dialogFormRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (isEdit.value) {
          const res = await updateSale(currentEditId.value, dialogForm)
          if (res.code === 200) {
            ElMessage.success('更新成功')
            dialogVisible.value = false
            await loadData()
          }
        } else {
          const res = await createSale(dialogForm)
          if (res.code === 200) {
            ElMessage.success('创建成功')
            dialogVisible.value = false
            await loadData()
          }
        }
      } catch (error) {
        console.error('提交失败:', error)
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleDialogClose = () => {
  if (dialogFormRef.value) {
    dialogFormRef.value.resetFields()
  }
}

onMounted(() => {
  loadData()
  loadCustomerOptions()
})
</script>

<style scoped>
.sale-page {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 600;
}

.filter-bar {
  margin-bottom: 20px;
  display: flex;
  align-items: center;
}

:deep(.el-table) {
  transition: all 0.3s ease;
}

:deep(.el-table__row:hover) {
  background-color: #f5f7fa;
}

:deep(.el-button--link) {
  transition: all 0.3s ease;
}

:deep(.el-button--link:hover) {
  transform: translateX(2px);
}
</style>
