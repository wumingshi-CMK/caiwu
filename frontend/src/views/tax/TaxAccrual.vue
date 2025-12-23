<template>
  <div class="tax-accrual-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>税金计提</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增税金计提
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
          v-model="filterTaxTypeId"
          placeholder="选择税种"
          clearable
          filterable
          style="width: 200px; margin-left: 10px;"
          @change="handleFilterChange"
        >
          <el-option
            v-for="taxType in taxTypeOptions"
            :key="taxType.id"
            :label="taxType.tax_name"
            :value="taxType.id"
          />
        </el-select>
      </div>
      
      <!-- 税金计提列表 -->
      <el-table
        :data="tableData"
        border
        style="width: 100%; margin-top: 20px;"
        v-loading="loading"
      >
        <el-table-column prop="tax_name" label="税种" min-width="150" />
        <el-table-column prop="accrual_date" label="计提日期" width="150">
          <template #default="{ row }">
            {{ formatDate(row.accrual_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="tax_base" label="计税基数" width="150" align="right">
          <template #default="{ row }">
            ¥{{ formatAmount(row.tax_base) }}
          </template>
        </el-table-column>
        <el-table-column prop="tax_rate" label="税率" width="100" align="right">
          <template #default="{ row }">
            {{ (parseFloat(row.tax_rate) * 100).toFixed(2) }}%
          </template>
        </el-table-column>
        <el-table-column prop="tax_amount" label="税额" width="150" align="right">
          <template #default="{ row }">
            <strong>¥{{ formatAmount(row.tax_amount) }}</strong>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="200" show-overflow-tooltip />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.voucher_id ? 'success' : 'warning'">
              {{ row.voucher_id ? '已纳税' : '待纳税' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="!row.voucher_id"
              type="success"
              link
              size="small"
              @click="handleCreateVoucher(row)"
            >
              生成纳税凭证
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
      width="600px"
      @close="handleDialogClose"
    >
      <el-form
        ref="dialogFormRef"
        :model="dialogForm"
        :rules="dialogRules"
        label-width="120px"
      >
        <el-form-item label="税种" prop="tax_type_id">
          <el-select
            v-model="dialogForm.tax_type_id"
            placeholder="请选择税种"
            style="width: 100%"
            filterable
            @change="handleTaxTypeChange"
          >
            <el-option
              v-for="taxType in taxTypeOptions"
              :key="taxType.id"
              :label="`${taxType.tax_name} (${(parseFloat(taxType.tax_rate) * 100).toFixed(2)}%)`"
              :value="taxType.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="计提日期" prop="accrual_date">
          <el-date-picker
            v-model="dialogForm.accrual_date"
            type="date"
            placeholder="选择计提日期"
            value-format="YYYY-MM-DD"
            format="YYYY年MM月DD日"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="计税基数" prop="tax_base">
          <el-input-number
            v-model="dialogForm.tax_base"
            :precision="2"
            :min="0"
            :step="0.01"
            style="width: 100%"
            placeholder="请输入计税基数"
            @change="handleTaxBaseChange"
          />
        </el-form-item>
        
        <el-form-item label="税额（自动计算）">
          <el-input
            :value="formatAmount(calculatedTaxAmount)"
            disabled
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
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import {
  getTaxAccrualList,
  createTaxAccrual,
  updateTaxAccrual,
  deleteTaxAccrual,
  createVoucherForTaxAccrual
} from '@/api/tax'
import { getTaxTypeList } from '@/api/tax'

const loading = ref(false)
const tableData = ref([])
const dateRange = ref(null)
const filterTaxTypeId = ref(null)
const taxTypeOptions = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const dialogFormRef = ref(null)
const currentEditId = ref(null)
const selectedTaxRate = ref(0)

const dialogTitle = computed(() => {
  return isEdit.value ? '编辑税金计提' : '新增税金计提'
})

const dialogForm = reactive({
  tax_type_id: null,
  accrual_date: '',
  tax_base: 0,
  remark: ''
})

const calculatedTaxAmount = computed(() => {
  if (dialogForm.tax_base && selectedTaxRate.value) {
    return parseFloat(dialogForm.tax_base) * parseFloat(selectedTaxRate.value)
  }
  return 0
})

const dialogRules = {
  tax_type_id: [
    { required: true, message: '请选择税种', trigger: 'change' }
  ],
  accrual_date: [
    { required: true, message: '请选择计提日期', trigger: 'change' }
  ],
  tax_base: [
    { required: true, message: '请输入计税基数', trigger: 'blur' },
    { type: 'number', min: 0.01, message: '计税基数必须大于0', trigger: 'blur' }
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
    // 支持从路由参数中获取税种ID（用于税务统计页面跳转）
    const route = useRoute()
    const taxTypeIdFromRoute = route.query.tax_type_id
    if (taxTypeIdFromRoute) {
      params.tax_type_id = taxTypeIdFromRoute
      filterTaxTypeId.value = parseInt(taxTypeIdFromRoute)
    } else if (filterTaxTypeId.value) {
      params.tax_type_id = filterTaxTypeId.value
    }
    const res = await getTaxAccrualList(params)
    if (res.code === 200) {
      tableData.value = res.data || []
    }
  } catch (error) {
    console.error('加载税金计提列表失败:', error)
  } finally {
    loading.value = false
  }
}

const loadTaxTypeOptions = async () => {
  try {
    const res = await getTaxTypeList()
    if (res.code === 200) {
      taxTypeOptions.value = res.data || []
    }
  } catch (error) {
    console.error('加载税种选项失败:', error)
  }
}

const handleDateChange = () => {
  loadData()
}

const handleFilterChange = () => {
  loadData()
}

const handleTaxTypeChange = () => {
  const taxType = taxTypeOptions.value.find(t => t.id === dialogForm.tax_type_id)
  if (taxType) {
    selectedTaxRate.value = parseFloat(taxType.tax_rate) || 0
  }
}

const handleTaxBaseChange = () => {
  // 计税基数改变时，税额会自动计算
}

const handleAdd = () => {
  isEdit.value = false
  currentEditId.value = null
  dialogForm.tax_type_id = null
  dialogForm.accrual_date = new Date().toISOString().split('T')[0]
  dialogForm.tax_base = 0
  dialogForm.remark = ''
  selectedTaxRate.value = 0
  dialogVisible.value = true
  loadTaxTypeOptions()
}

const handleEdit = async (row) => {
  isEdit.value = true
  currentEditId.value = row.id
  dialogForm.tax_type_id = row.tax_type_id
  dialogForm.accrual_date = row.accrual_date
  dialogForm.tax_base = parseFloat(row.tax_base) || 0
  dialogForm.remark = row.remark || ''
  selectedTaxRate.value = parseFloat(row.tax_rate) || 0
  dialogVisible.value = true
  loadTaxTypeOptions()
}

const handleCreateVoucher = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要为税金计提"${row.tax_name}"生成纳税凭证吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const voucherDate = new Date().toISOString().split('T')[0]
    const res = await createVoucherForTaxAccrual(row.id, voucherDate)
    if (res.code === 200) {
      ElMessage.success('纳税凭证生成成功')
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
      `确定要删除这条税金计提记录吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await deleteTaxAccrual(row.id)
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
          const res = await updateTaxAccrual(currentEditId.value, dialogForm)
          if (res.code === 200) {
            ElMessage.success('更新成功')
            dialogVisible.value = false
            await loadData()
          }
        } else {
          const res = await createTaxAccrual(dialogForm)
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
  loadTaxTypeOptions()
})
</script>

<style scoped>
.tax-accrual-page {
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
