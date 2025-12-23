<template>
  <div class="purchase-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>采购记录</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增采购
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
          v-model="filterSupplierId"
          placeholder="选择供应商"
          clearable
          filterable
          style="width: 200px; margin-left: 10px;"
          @change="handleFilterChange"
        >
          <el-option
            v-for="supplier in supplierOptions"
            :key="supplier.id"
            :label="supplier.supplier_name"
            :value="supplier.id"
          />
        </el-select>
      </div>
      
      <!-- 采购列表 -->
      <el-table
        :data="tableData"
        border
        style="width: 100%; margin-top: 20px;"
        v-loading="loading"
        @row-click="handleRowClick"
      >
        <el-table-column prop="supplier_name" label="供应商" min-width="150" />
        <el-table-column prop="purchase_date" label="采购日期" width="150">
          <template #default="{ row }">
            {{ formatDate(row.purchase_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="purchase_amount" label="采购金额" width="150" align="right">
          <template #default="{ row }">
            ¥{{ formatAmount(row.purchase_amount) }}
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="200" show-overflow-tooltip />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.voucher_id ? 'success' : 'warning'">
              {{ row.voucher_id ? '已支付' : '待支付' }}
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
              生成付款凭证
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
        <el-form-item label="供应商" prop="supplier_id">
          <el-select
            v-model="dialogForm.supplier_id"
            placeholder="请选择供应商"
            style="width: 100%"
            filterable
          >
            <el-option
              v-for="supplier in supplierOptions"
              :key="supplier.id"
              :label="supplier.supplier_name"
              :value="supplier.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="采购日期" prop="purchase_date">
          <el-date-picker
            v-model="dialogForm.purchase_date"
            type="date"
            placeholder="选择采购日期"
            value-format="YYYY-MM-DD"
            format="YYYY年MM月DD日"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="采购金额" prop="purchase_amount">
          <el-input-number
            v-model="dialogForm.purchase_amount"
            :precision="2"
            :min="0"
            :step="0.01"
            style="width: 100%"
            placeholder="请输入采购金额"
          />
        </el-form-item>
        
        <el-form-item label="应付账款科目" prop="payable_subject_id">
          <el-select
            v-model="dialogForm.payable_subject_id"
            placeholder="请选择应付账款科目"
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
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import {
  getPurchaseList,
  createPurchase,
  updatePurchase,
  deletePurchase,
  createVoucherForPurchase
} from '@/api/purchase'
import { getSupplierList } from '@/api/supplier'
import { getSubjectList } from '@/api/accountSubject'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const tableData = ref([])
const dateRange = ref(null)
const filterSupplierId = ref(null)
const supplierOptions = ref([])
const subjectOptions = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const dialogFormRef = ref(null)
const currentEditId = ref(null)

const dialogTitle = computed(() => {
  return isEdit.value ? '编辑采购记录' : '新增采购记录'
})

const dialogForm = reactive({
  supplier_id: null,
  purchase_date: '',
  purchase_amount: 0,
  payable_subject_id: null,
  remark: ''
})

const dialogRules = {
  supplier_id: [
    { required: true, message: '请选择供应商', trigger: 'change' }
  ],
  purchase_date: [
    { required: true, message: '请选择采购日期', trigger: 'change' }
  ],
  purchase_amount: [
    { required: true, message: '请输入采购金额', trigger: 'blur' },
    { type: 'number', min: 0.01, message: '采购金额必须大于0', trigger: 'blur' }
  ],
  payable_subject_id: [
    { required: true, message: '请选择应付账款科目', trigger: 'change' }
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
    // 支持从路由参数中获取供应商ID（用于应付账款统计页面跳转）
    // 只有在路由参数存在且用户没有手动更改筛选条件时才使用路由参数
    const supplierIdFromRoute = route.query.supplier_id
    if (supplierIdFromRoute && filterSupplierId.value === null) {
      // 首次从统计页面跳转过来，使用路由参数
      const supplierId = parseInt(supplierIdFromRoute)
      if (!isNaN(supplierId)) {
        params.supplier_id = supplierId
        filterSupplierId.value = supplierId // 设置筛选条件用于显示
      }
    } else if (filterSupplierId.value) {
      // 用户手动选择的筛选条件
      params.supplier_id = filterSupplierId.value
    }
    const res = await getPurchaseList(params)
    if (res.code === 200) {
      tableData.value = res.data || []
    }
  } catch (error) {
    console.error('加载采购列表失败:', error)
  } finally {
    loading.value = false
  }
}

const loadSupplierOptions = async () => {
  try {
    const res = await getSupplierList()
    if (res.code === 200) {
      supplierOptions.value = res.data || []
    }
  } catch (error) {
    console.error('加载供应商选项失败:', error)
  }
}

const loadSubjectOptions = async () => {
  try {
    const res = await getSubjectList()
    if (res.code === 200) {
      // 筛选应付账款相关科目（通常科目编码包含2201或2202）
      subjectOptions.value = res.data.filter(s => 
        s.subject_code.startsWith('2201') || 
        s.subject_code.startsWith('2202') ||
        s.subject_name.includes('应付')
      ) || []
    }
  } catch (error) {
    console.error('加载科目选项失败:', error)
  }
}

const handleDateChange = () => {
  // 用户更改日期范围时，清除供应商筛选的路由参数（如果存在）
  if (route.query.supplier_id) {
    router.replace({
      path: route.path,
      query: { ...route.query, supplier_id: undefined }
    })
    filterSupplierId.value = null
  }
  loadData()
}

const handleFilterChange = () => {
  // 用户手动更改筛选条件时，清除路由参数
  if (route.query.supplier_id) {
    router.replace({
      path: route.path,
      query: { ...route.query, supplier_id: undefined }
    })
  }
  loadData()
}

const handleAdd = () => {
  isEdit.value = false
  currentEditId.value = null
  dialogForm.supplier_id = null
  dialogForm.purchase_date = new Date().toISOString().split('T')[0]
  dialogForm.purchase_amount = 0
  dialogForm.payable_subject_id = null
  dialogForm.remark = ''
  dialogVisible.value = true
  loadSupplierOptions()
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
  dialogForm.supplier_id = row.supplier_id
  dialogForm.purchase_date = row.purchase_date
  dialogForm.purchase_amount = parseFloat(row.purchase_amount) || 0
  dialogForm.payable_subject_id = row.payable_subject_id
  dialogForm.remark = row.remark || ''
  dialogVisible.value = true
  loadSupplierOptions()
  loadSubjectOptions()
}

const handleCreateVoucher = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要为采购记录"${row.supplier_name}"生成付款凭证吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await createVoucherForPurchase(row.id)
    if (res.code === 200) {
      ElMessage.success('付款凭证生成成功')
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
      `确定要删除这条采购记录吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await deletePurchase(row.id)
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
          const res = await updatePurchase(currentEditId.value, dialogForm)
          if (res.code === 200) {
            ElMessage.success('更新成功')
            dialogVisible.value = false
            await loadData()
          }
        } else {
          const res = await createPurchase(dialogForm)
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
  loadSupplierOptions()
})

// 监听路由参数变化，当从统计页面跳转时重新加载数据
watch(() => route.query.supplier_id, (newVal, oldVal) => {
  if (newVal !== oldVal) {
    loadData()
  }
})
</script>

<style scoped>
.purchase-page {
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
