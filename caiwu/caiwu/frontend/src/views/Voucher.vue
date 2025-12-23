<template>
  <div class="voucher-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>凭证管理</span>
          <div style="display: flex; gap: 10px;">
            <el-button type="success" @click="handleExport">
              <el-icon><Download /></el-icon>
              导出
            </el-button>
            <el-button type="primary" @click="handleAdd">
              <el-icon><Plus /></el-icon>
              新增凭证
            </el-button>
          </div>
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
          @change="handleFilterChange"
          clearable
          style="width: 280px;"
        />
        <el-input
          v-model="filterVoucherNo"
          placeholder="凭证编号"
          clearable
          style="width: 180px; margin-left: 10px;"
          @clear="handleFilterChange"
          @keyup.enter="handleFilterChange"
        />
        <el-input
          v-model="filterSummary"
          placeholder="摘要关键词"
          clearable
          style="width: 180px; margin-left: 10px;"
          @clear="handleFilterChange"
          @keyup.enter="handleFilterChange"
        />
        <el-select
          v-model="filterRelatedType"
          placeholder="关联类型"
          clearable
          style="width: 150px; margin-left: 10px;"
          @change="handleRelatedTypeChange"
        >
          <el-option label="供应商" value="supplier" />
          <el-option label="客户" value="customer" />
          <el-option label="员工" value="employee" />
          <el-option label="税种" value="tax" />
          <el-option label="本公司" value="company" />
        </el-select>
        <el-select
          v-if="filterRelatedType && filterRelatedType !== 'company'"
          v-model="filterRelatedId"
          :placeholder="getRelatedTypePlaceholder()"
          clearable
          filterable
          style="width: 200px; margin-left: 10px;"
          @change="handleFilterChange"
        >
          <el-option
            v-for="item in relatedOptions"
            :key="item.id"
            :label="item.name"
            :value="item.id"
          />
        </el-select>
        <el-button
          type="primary"
          style="margin-left: 10px;"
          @click="handleFilterChange"
        >
          查询
        </el-button>
        <el-button
          style="margin-left: 10px;"
          @click="handleResetFilter"
        >
          重置
        </el-button>
      </div>
      
      <!-- 凭证列表 -->
      <el-table
        :data="tableData"
        border
        style="width: 100%; margin-top: 20px;"
        v-loading="loading"
      >
        <el-table-column prop="voucher_no" label="凭证编号" width="150" />
        <el-table-column prop="voucher_date" label="凭证日期" width="150">
          <template #default="{ row }">
            {{ formatDate(row.voucher_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="related_company" label="关联公司" min-width="200" show-overflow-tooltip />
        <el-table-column prop="summary" label="摘要" min-width="200" show-overflow-tooltip />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              size="small"
              @click="handleView(row)"
            >
              查看
            </el-button>
            <el-button
              type="primary"
              link
              size="small"
              @click="handleEdit(row)"
            >
              编辑
            </el-button>
            <el-button
              type="danger"
              link
              size="small"
              @click="handleDelete(row)"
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
      width="900px"
      @close="handleDialogClose"
    >
      <el-form
        ref="dialogFormRef"
        :model="dialogForm"
        :rules="dialogRules"
        label-width="100px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="凭证编号" prop="voucher_no">
              <el-input
                v-model="dialogForm.voucher_no"
                placeholder="请输入凭证编号"
                :disabled="isEdit"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="凭证日期" prop="voucher_date">
              <el-date-picker
                v-model="dialogForm.voucher_date"
                type="date"
                placeholder="选择凭证日期"
                value-format="YYYY-MM-DD"
                format="YYYY年MM月DD日"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="凭证摘要" prop="summary">
          <el-input
            v-model="dialogForm.summary"
            type="textarea"
            :rows="2"
            placeholder="请输入凭证摘要"
          />
        </el-form-item>
        
        <!-- 分录表格 -->
        <el-form-item label="凭证分录" prop="entries" required>
          <div class="entries-table">
            <el-table
              :data="dialogForm.entries"
              border
              style="width: 100%"
            >
              <el-table-column label="序号" width="60" type="index" />
              <el-table-column label="会计科目" min-width="200">
                <template #default="{ row, $index }">
                  <el-select
                    v-model="row.subject_id"
                    placeholder="选择科目"
                    filterable
                    style="width: 100%"
                    @change="handleSubjectChange($index)"
                  >
                    <el-option
                      v-for="subject in subjectOptions"
                      :key="subject.id"
                      :label="`${subject.subject_code} - ${subject.subject_name}`"
                      :value="subject.id"
                    />
                  </el-select>
                </template>
              </el-table-column>
              <el-table-column label="借方金额" width="150">
                <template #default="{ row, $index }">
                  <el-input-number
                    v-model="row.debit_amount"
                    :precision="2"
                    :min="0"
                    :step="0.01"
                    style="width: 100%"
                    @change="(val) => handleDebitChange(val, $index)"
                    @blur="() => handleAmountBlur($index)"
                  />
                </template>
              </el-table-column>
              <el-table-column label="贷方金额" width="150">
                <template #default="{ row, $index }">
                  <el-input-number
                    v-model="row.credit_amount"
                    :precision="2"
                    :min="0"
                    :step="0.01"
                    style="width: 100%"
                    @change="(val) => handleCreditChange(val, $index)"
                    @blur="() => handleAmountBlur($index)"
                  />
                </template>
              </el-table-column>
              <el-table-column label="摘要" min-width="150">
                <template #default="{ row }">
                  <el-input
                    v-model="row.summary"
                    placeholder="分录摘要"
                  />
                </template>
              </el-table-column>
              <el-table-column label="操作" width="80" fixed="right">
                <template #default="{ $index }">
                  <el-button
                    type="danger"
                    link
                    size="small"
                    :disabled="dialogForm.entries.length <= 1"
                    @click="handleRemoveEntry($index)"
                  >
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
            
            <div class="entries-actions">
              <el-button type="primary" link @click="handleAddEntry">
                <el-icon><Plus /></el-icon>
                添加分录
              </el-button>
            </div>
            
            <!-- 借贷平衡提示 -->
            <div class="balance-info">
              <span>借方合计：<strong :class="{ 'error': !isBalance }">¥{{ formatAmount(totalDebit) }}</strong></span>
              <span>贷方合计：<strong :class="{ 'error': !isBalance }">¥{{ formatAmount(totalCredit) }}</strong></span>
              <span :class="{ 'error': !isBalance, 'success': isBalance }">
                {{ isBalance ? '✓ 借贷平衡' : '✗ 借贷不平衡' }}
              </span>
            </div>
          </div>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" :disabled="!isBalance" @click="handleDialogSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
    
    <!-- 查看对话框 -->
    <el-dialog
      v-model="viewDialogVisible"
      title="凭证详情"
      width="900px"
    >
      <div v-if="viewData">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="凭证编号">{{ viewData.voucher_no }}</el-descriptions-item>
          <el-descriptions-item label="凭证日期">{{ formatDate(viewData.voucher_date) }}</el-descriptions-item>
          <el-descriptions-item label="关联公司">{{ viewData.related_company || '本公司' }}</el-descriptions-item>
          <el-descriptions-item label="凭证摘要">{{ viewData.summary || '-' }}</el-descriptions-item>
        </el-descriptions>
        
        <el-table
          :data="viewData.entries"
          border
          style="width: 100%; margin-top: 20px;"
        >
          <el-table-column label="序号" width="60" type="index" />
          <el-table-column label="会计科目" min-width="200">
            <template #default="{ row }">
              {{ getSubjectName(row.subject_id) }}
            </template>
          </el-table-column>
          <el-table-column label="借方金额" width="150" align="right">
            <template #default="{ row }">
              {{ formatAmount(row.debit_amount) }}
            </template>
          </el-table-column>
          <el-table-column label="贷方金额" width="150" align="right">
            <template #default="{ row }">
              {{ formatAmount(row.credit_amount) }}
            </template>
          </el-table-column>
          <el-table-column label="摘要" min-width="150">
            <template #default="{ row }">
              {{ row.summary || '-' }}
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Download } from '@element-plus/icons-vue'
import {
  getVoucherList,
  getVoucher,
  createVoucher,
  updateVoucher,
  deleteVoucher
} from '@/api/voucher'
import { getSubjectList } from '@/api/accountSubject'
import { getSupplierList } from '@/api/supplier'
import { getCustomerList } from '@/api/customer'
import { getEmployeeList } from '@/api/employee'
import { getTaxTypeList } from '@/api/tax'
import { useUserStore } from '@/stores/user'

const loading = ref(false)
const tableData = ref([])
const dateRange = ref(null)
const filterVoucherNo = ref('')
const filterSummary = ref('')
const filterRelatedType = ref('')
const filterRelatedId = ref(null)
const dialogVisible = ref(false)
const viewDialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const dialogFormRef = ref(null)
const subjectOptions = ref([])
const viewData = ref(null)
const currentEditId = ref(null)
const supplierOptions = ref([])
const customerOptions = ref([])
const employeeOptions = ref([])
const taxTypeOptions = ref([])
const relatedOptions = computed(() => {
  if (filterRelatedType.value === 'supplier') {
    return supplierOptions.value.map(s => ({ id: s.id, name: s.supplier_name }))
  } else if (filterRelatedType.value === 'customer') {
    return customerOptions.value.map(c => ({ id: c.id, name: c.customer_name }))
  } else if (filterRelatedType.value === 'employee') {
    return employeeOptions.value.map(e => ({ id: e.id, name: e.employee_name }))
  } else if (filterRelatedType.value === 'tax') {
    return taxTypeOptions.value.map(t => ({ id: t.id, name: t.tax_name }))
  }
  return []
})

const dialogTitle = computed(() => {
  return isEdit.value ? '编辑凭证' : '新增凭证'
})

const dialogForm = reactive({
  voucher_no: '',
  voucher_date: '',
  summary: '',
  entries: [
    {
      subject_id: null,
      debit_amount: 0,
      credit_amount: 0,
      summary: ''
    }
  ]
})

const totalDebit = computed(() => {
  return dialogForm.entries.reduce((sum, entry) => sum + (parseFloat(entry.debit_amount) || 0), 0)
})

const totalCredit = computed(() => {
  return dialogForm.entries.reduce((sum, entry) => sum + (parseFloat(entry.credit_amount) || 0), 0)
})

const isBalance = computed(() => {
  return Math.abs(totalDebit.value - totalCredit.value) < 0.01
})

const dialogRules = {
  voucher_no: [
    { required: true, message: '请输入凭证编号', trigger: 'blur' }
  ],
  voucher_date: [
    { required: true, message: '请选择凭证日期', trigger: 'change' }
  ],
  entries: [
    {
      validator: (rule, value, callback) => {
        if (!value || value.length === 0) {
          callback(new Error('至少需要一条分录'))
          return
        }
        for (let i = 0; i < value.length; i++) {
          const entry = value[i]
          if (!entry.subject_id) {
            callback(new Error(`第${i + 1}行请选择会计科目`))
            return
          }
          if ((entry.debit_amount || 0) === 0 && (entry.credit_amount || 0) === 0) {
            callback(new Error(`第${i + 1}行借方和贷方金额不能同时为0`))
            return
          }
          // 允许同时有借方和贷方金额，提交时会在后台处理
        }
        callback()
      },
      trigger: 'change'
    }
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

const getSubjectName = (subjectId) => {
  const subject = subjectOptions.value.find(s => s.id === subjectId)
  return subject ? `${subject.subject_code} - ${subject.subject_name}` : '-'
}

const loadData = async () => {
  loading.value = true
  try {
    const params = {}
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    if (filterVoucherNo.value) {
      params.voucher_no = filterVoucherNo.value
    }
    if (filterSummary.value) {
      params.summary_keyword = filterSummary.value
    }
    if (filterRelatedType.value) {
      params.related_type = filterRelatedType.value
    }
    if (filterRelatedId.value) {
      params.related_id = filterRelatedId.value
    }
    const res = await getVoucherList(params)
    if (res.code === 200) {
      tableData.value = res.data || []
    }
  } catch (error) {
    console.error('加载凭证列表失败:', error)
  } finally {
    loading.value = false
  }
}

const loadSubjectOptions = async () => {
  try {
    const res = await getSubjectList()
    if (res.code === 200) {
      subjectOptions.value = res.data || []
    }
  } catch (error) {
    console.error('加载科目选项失败:', error)
  }
}

const handleFilterChange = () => {
  loadData()
}

const handleRelatedTypeChange = () => {
  // 切换关联类型时，清空关联对象ID
  filterRelatedId.value = null
  loadData()
}

const handleResetFilter = () => {
  dateRange.value = null
  filterVoucherNo.value = ''
  filterSummary.value = ''
  filterRelatedType.value = ''
  filterRelatedId.value = null
  loadData()
}

const getRelatedTypePlaceholder = () => {
  const map = {
    supplier: '选择供应商',
    customer: '选择客户',
    employee: '选择员工',
    tax: '选择税种'
  }
  return map[filterRelatedType.value] || '选择关联对象'
}

const loadRelatedOptions = async () => {
  try {
    // 并行加载所有选项数据
    const [supplierRes, customerRes, employeeRes, taxRes] = await Promise.all([
      getSupplierList(),
      getCustomerList(),
      getEmployeeList(),
      getTaxTypeList()
    ])
    
    if (supplierRes.code === 200) {
      supplierOptions.value = supplierRes.data || []
    }
    if (customerRes.code === 200) {
      customerOptions.value = customerRes.data || []
    }
    if (employeeRes.code === 200) {
      employeeOptions.value = employeeRes.data || []
    }
    if (taxRes.code === 200) {
      taxTypeOptions.value = taxRes.data || []
    }
  } catch (error) {
    console.error('加载关联选项失败:', error)
  }
}

const handleAdd = () => {
  isEdit.value = false
  currentEditId.value = null
  dialogForm.voucher_no = ''
  dialogForm.voucher_date = new Date().toISOString().split('T')[0]
  dialogForm.summary = ''
  dialogForm.entries = [
    {
      subject_id: null,
      debit_amount: 0,
      credit_amount: 0,
      summary: ''
    }
  ]
  dialogVisible.value = true
  loadSubjectOptions()
}

const handleEdit = async (row) => {
  isEdit.value = true
  currentEditId.value = row.id
  try {
    const res = await getVoucher(row.id)
    if (res.code === 200) {
      const data = res.data
      dialogForm.voucher_no = data.voucher_no
      dialogForm.voucher_date = data.voucher_date
      dialogForm.summary = data.summary || ''
      dialogForm.entries = (data.entries || []).map(entry => ({
        subject_id: entry.subject_id,
        debit_amount: parseFloat(entry.debit_amount) || 0,
        credit_amount: parseFloat(entry.credit_amount) || 0,
        summary: entry.summary || ''
      }))
      dialogVisible.value = true
      loadSubjectOptions()
    }
  } catch (error) {
    console.error('加载凭证详情失败:', error)
  }
}

const handleView = async (row) => {
  try {
    const res = await getVoucher(row.id)
    if (res.code === 200) {
      viewData.value = res.data
      await loadSubjectOptions()
      viewDialogVisible.value = true
    }
  } catch (error) {
    console.error('加载凭证详情失败:', error)
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除凭证"${row.voucher_no}"吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await deleteVoucher(row.id)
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

const handleAddEntry = () => {
  dialogForm.entries.push({
    subject_id: null,
    debit_amount: 0,
    credit_amount: 0,
    summary: ''
  })
}

const handleRemoveEntry = (index) => {
  dialogForm.entries.splice(index, 1)
}

const handleSubjectChange = (index) => {
  // 科目改变时的处理
}

const handleDebitChange = (val, index) => {
  // 金额改变时自动校验平衡
  if (dialogFormRef.value) {
    dialogFormRef.value.validateField('entries')
  }
}

const handleCreditChange = (val, index) => {
  // 金额改变时自动校验平衡
  if (dialogFormRef.value) {
    dialogFormRef.value.validateField('entries')
  }
}

const handleAmountBlur = (index) => {
  // 不做任何处理，允许同时有借方和贷方，由后台处理
}

const handleAmountChange = () => {
  // 金额改变时自动校验平衡（保留此方法以兼容其他可能的调用）
  if (dialogFormRef.value) {
    dialogFormRef.value.validateField('entries')
  }
}

const handleDialogSubmit = async () => {
  if (!dialogFormRef.value) return
  
  await dialogFormRef.value.validate(async (valid) => {
    if (valid && isBalance.value) {
      submitLoading.value = true
      try {
        // 直接提交，允许一行同时有借方和贷方，由后台处理
        const data = {
          voucher_date: dialogForm.voucher_date,
          summary: dialogForm.summary,
          entries: dialogForm.entries.map((entry, index) => ({
            subject_id: entry.subject_id,
            debit_amount: parseFloat(entry.debit_amount) || 0,
            credit_amount: parseFloat(entry.credit_amount) || 0,
            summary: entry.summary || '',
            sort_order: index
          }))
        }
        
        if (isEdit.value) {
          const res = await updateVoucher(currentEditId.value, data)
          if (res.code === 200) {
            ElMessage.success('更新成功')
            dialogVisible.value = false
            await loadData()
          }
        } else {
          data.voucher_no = dialogForm.voucher_no
          const res = await createVoucher(data)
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
    } else if (!isBalance.value) {
      ElMessage.warning('请确保借贷平衡后再提交')
    }
  })
}

const handleDialogClose = () => {
  if (dialogFormRef.value) {
    dialogFormRef.value.resetFields()
  }
}

const handleExport = async () => {
  try {
    // 构建导出URL，包含当前筛选条件
    const params = new URLSearchParams()
    if (dateRange.value && dateRange.value.length === 2) {
      params.append('start_date', dateRange.value[0])
      params.append('end_date', dateRange.value[1])
    }
    if (filterVoucherNo.value) {
      params.append('voucher_no', filterVoucherNo.value)
    }
    
    // 使用axios下载文件
    const { default: axios } = await import('axios')
    const userStore = useUserStore()
    const token = userStore.token
    
    if (!token) {
      ElMessage.error('请先登录')
      return
    }
    
    const url = `/api/export/voucher?${params.toString()}`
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
    link.download = `凭证数据_${new Date().toISOString().split('T')[0]}.xlsx`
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
  loadSubjectOptions()
  loadRelatedOptions()
})
</script>

<style scoped>
.voucher-page {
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

.filter-bar {
  margin-bottom: 20px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background-color: var(--bg-secondary);
  border-radius: 8px;
  border: 1px solid var(--border-light);
}

.entries-table {
  width: 100%;
}

.entries-actions {
  margin-top: 12px;
  text-align: left;
}

.balance-info {
  margin-top: 16px;
  padding: 16px;
  background-color: var(--bg-color);
  border-radius: 8px;
  border: 1px solid var(--border-light);
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 14px;
  transition: var(--transition-base);
}

.balance-info:hover {
  background-color: var(--bg-secondary);
}

.balance-info .error {
  color: var(--danger-color);
}

.balance-info .success {
  color: var(--success-color);
  font-weight: 600;
}

.balance-info strong {
  font-size: 16px;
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

:deep(.el-table--striped .el-table__body tr.el-table__row--striped td) {
  background-color: var(--bg-color);
}

:deep(.el-table__row) {
  transition: var(--transition-base);
}

:deep(.el-table__row:hover) {
  background-color: var(--primary-light);
}

:deep(.el-button--link) {
  transition: var(--transition-base);
}

:deep(.el-button--link:hover) {
  transform: translateX(2px);
  color: var(--primary-color);
}

:deep(.el-input-number) {
  width: 100%;
}

:deep(.el-input-number .el-input__wrapper) {
  padding-left: 0;
  padding-right: 0;
}
</style>
