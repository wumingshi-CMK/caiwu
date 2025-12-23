<template>
  <div class="expense-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>费用报销</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增费用报销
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
          v-model="filterEmployeeId"
          placeholder="选择员工"
          clearable
          filterable
          style="width: 200px; margin-left: 10px;"
          @change="handleFilterChange"
        >
          <el-option
            v-for="employee in employeeOptions"
            :key="employee.id"
            :label="employee.employee_name"
            :value="employee.id"
          />
        </el-select>
      </div>
      
      <!-- 费用列表 -->
      <el-table
        :data="tableData"
        border
        style="width: 100%; margin-top: 20px;"
        v-loading="loading"
      >
        <el-table-column prop="employee_name" label="员工" width="120" />
        <el-table-column prop="expense_type_name" label="费用类型" width="150" />
        <el-table-column prop="expense_amount" label="费用金额" width="150" align="right">
          <template #default="{ row }">
            ¥{{ formatAmount(row.expense_amount) }}
          </template>
        </el-table-column>
        <el-table-column prop="expense_date" label="费用日期" width="150">
          <template #default="{ row }">
            {{ formatDate(row.expense_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="200" show-overflow-tooltip />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.voucher_id ? 'success' : 'warning'">
              {{ row.voucher_id ? '已报销' : '待报销' }}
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
              生成报销凭证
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
      
      <!-- 待报销汇总 -->
      <el-card style="margin-top: 20px;" v-if="pendingStatistics.length > 0">
        <template #header>
          <div class="card-header">
            <span>待报销汇总</span>
            <el-button type="success" @click="handleBatchReimburse">
              <el-icon><Money /></el-icon>
              批量报销
            </el-button>
          </div>
        </template>
        <el-table
          :data="pendingStatistics"
          border
          style="width: 100%"
        >
          <el-table-column prop="employee_name" label="员工" width="150" />
          <el-table-column prop="expense_count" label="费用笔数" width="120" align="center" />
          <el-table-column prop="total_amount" label="待报销金额" width="150" align="right">
            <template #default="{ row }">
              <strong>¥{{ formatAmount(row.total_amount) }}</strong>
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
        <el-form-item label="员工" prop="employee_id">
          <el-select
            v-model="dialogForm.employee_id"
            placeholder="请选择员工"
            style="width: 100%"
            filterable
          >
            <el-option
              v-for="employee in employeeOptions"
              :key="employee.id"
              :label="employee.employee_name"
              :value="employee.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="费用类型" prop="expense_type_id">
          <el-select
            v-model="dialogForm.expense_type_id"
            placeholder="请选择费用类型"
            style="width: 100%"
            filterable
          >
            <el-option
              v-for="type in expenseTypeOptions"
              :key="type.id"
              :label="type.expense_type_name"
              :value="type.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="费用金额" prop="expense_amount">
          <el-input-number
            v-model="dialogForm.expense_amount"
            :precision="2"
            :min="0"
            :step="0.01"
            style="width: 100%"
            placeholder="请输入费用金额"
          />
        </el-form-item>
        
        <el-form-item label="费用日期" prop="expense_date">
          <el-date-picker
            v-model="dialogForm.expense_date"
            type="date"
            placeholder="选择费用日期"
            value-format="YYYY-MM-DD"
            format="YYYY年MM月DD日"
            style="width: 100%"
          />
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
    
    <!-- 批量报销对话框 -->
    <el-dialog
      v-model="batchReimburseDialogVisible"
      title="批量报销"
      width="600px"
    >
      <div>
        <p>确定要批量报销以下费用吗？</p>
        <el-table
          :data="pendingStatistics"
          border
          style="width: 100%; margin-top: 20px;"
        >
          <el-table-column prop="employee_name" label="员工" width="150" />
          <el-table-column prop="expense_count" label="费用笔数" width="120" align="center" />
          <el-table-column prop="total_amount" label="报销金额" width="150" align="right">
            <template #default="{ row }">
              ¥{{ formatAmount(row.total_amount) }}
            </template>
          </el-table-column>
        </el-table>
        <div style="margin-top: 20px; text-align: right;">
          <strong>合计：¥{{ formatAmount(pendingStatistics.reduce((sum, item) => sum + (parseFloat(item.total_amount) || 0), 0)) }}</strong>
        </div>
      </div>
      <template #footer>
        <el-button @click="batchReimburseDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleBatchReimburseSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Money } from '@element-plus/icons-vue'
import {
  getExpenseList,
  createExpense,
  updateExpense,
  deleteExpense,
  getPendingExpenseStatistics,
  batchCreateVoucherForExpenses,
  createVoucherForExpense
} from '@/api/expense'
import { getEmployeeList } from '@/api/employee'
import { getExpenseTypeList } from '@/api/expense'

const loading = ref(false)
const tableData = ref([])
const dateRange = ref(null)
const filterEmployeeId = ref(null)
const employeeOptions = ref([])
const expenseTypeOptions = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const dialogFormRef = ref(null)
const currentEditId = ref(null)
const pendingStatistics = ref([])
const batchReimburseDialogVisible = ref(false)

const dialogTitle = computed(() => {
  return isEdit.value ? '编辑费用报销' : '新增费用报销'
})

const dialogForm = reactive({
  employee_id: null,
  expense_type_id: null,
  expense_amount: 0,
  expense_date: '',
  remark: ''
})

const dialogRules = {
  employee_id: [
    { required: true, message: '请选择员工', trigger: 'change' }
  ],
  expense_type_id: [
    { required: true, message: '请选择费用类型', trigger: 'change' }
  ],
  expense_amount: [
    { required: true, message: '请输入费用金额', trigger: 'blur' },
    { type: 'number', min: 0.01, message: '费用金额必须大于0', trigger: 'blur' }
  ],
  expense_date: [
    { required: true, message: '请选择费用日期', trigger: 'change' }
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
    if (filterEmployeeId.value) {
      params.employee_id = filterEmployeeId.value
    }
    const res = await getExpenseList(params)
    if (res.code === 200) {
      tableData.value = res.data || []
    }
    // 加载待报销统计
    await loadPendingStatistics()
  } catch (error) {
    console.error('加载费用列表失败:', error)
  } finally {
    loading.value = false
  }
}

const loadPendingStatistics = async () => {
  try {
    const res = await getPendingExpenseStatistics()
    if (res.code === 200) {
      pendingStatistics.value = res.data || []
    }
  } catch (error) {
    console.error('加载待报销统计失败:', error)
  }
}

const loadEmployeeOptions = async () => {
  try {
    const res = await getEmployeeList()
    if (res.code === 200) {
      employeeOptions.value = res.data || []
    }
  } catch (error) {
    console.error('加载员工选项失败:', error)
  }
}

const loadExpenseTypeOptions = async () => {
  try {
    const res = await getExpenseTypeList()
    if (res.code === 200) {
      expenseTypeOptions.value = res.data || []
    }
  } catch (error) {
    console.error('加载费用类型选项失败:', error)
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
  dialogForm.employee_id = null
  dialogForm.expense_type_id = null
  dialogForm.expense_amount = 0
  dialogForm.expense_date = new Date().toISOString().split('T')[0]
  dialogForm.remark = ''
  dialogVisible.value = true
  loadEmployeeOptions()
  loadExpenseTypeOptions()
}

const handleViewDetail = (row) => {
  handleEdit(row)
}

const handleEdit = async (row) => {
  isEdit.value = true
  currentEditId.value = row.id
  dialogForm.employee_id = row.employee_id
  dialogForm.expense_type_id = row.expense_type_id
  dialogForm.expense_amount = parseFloat(row.expense_amount) || 0
  dialogForm.expense_date = row.expense_date
  dialogForm.remark = row.remark || ''
  dialogVisible.value = true
  loadEmployeeOptions()
  loadExpenseTypeOptions()
}

const handleCreateVoucher = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要为员工"${row.employee_name}"的费用记录生成报销凭证吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const voucherDate = new Date().toISOString().split('T')[0]
    const res = await createVoucherForExpense(row.id, voucherDate)
    if (res.code === 200) {
      ElMessage.success('报销凭证生成成功')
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
      `确定要删除这条费用记录吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await deleteExpense(row.id)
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
          const res = await updateExpense(currentEditId.value, dialogForm)
          if (res.code === 200) {
            ElMessage.success('更新成功')
            dialogVisible.value = false
            await loadData()
          }
        } else {
          const res = await createExpense(dialogForm)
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

const handleBatchReimburse = () => {
  if (pendingStatistics.value.length === 0) {
    ElMessage.warning('没有待报销的费用')
    return
  }
  batchReimburseDialogVisible.value = true
}

const handleBatchReimburseSubmit = async () => {
  try {
    // 获取所有待报销的费用ID
    const pendingExpenses = tableData.value.filter(e => !e.voucher_id)
    if (pendingExpenses.length === 0) {
      ElMessage.warning('没有待报销的费用')
      return
    }
    
    const expenseIds = pendingExpenses.map(e => e.id)
    const res = await batchCreateVoucherForExpenses({
      expense_ids: expenseIds,
      voucher_date: new Date().toISOString().split('T')[0]
    })
    
    if (res.code === 200) {
      ElMessage.success('批量报销成功')
      batchReimburseDialogVisible.value = false
      await loadData()
    }
  } catch (error) {
    console.error('批量报销失败:', error)
  }
}

onMounted(() => {
  loadData()
  loadEmployeeOptions()
  loadExpenseTypeOptions()
})
</script>

<style scoped>
.expense-page {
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
