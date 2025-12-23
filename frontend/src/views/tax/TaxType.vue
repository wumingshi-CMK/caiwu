<template>
  <div class="tax-type-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>税种设置</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增税种
          </el-button>
        </div>
      </template>
      
      <el-table
        :data="tableData"
        border
        style="width: 100%"
        v-loading="loading"
      >
        <el-table-column prop="tax_name" label="税种名称" min-width="200" />
        <el-table-column prop="tax_rate" label="税率" width="150" align="right">
          <template #default="{ row }">
            {{ (parseFloat(row.tax_rate) * 100).toFixed(2) }}%
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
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
        label-width="100px"
      >
        <el-form-item label="税种名称" prop="tax_name">
          <el-input
            v-model="dialogForm.tax_name"
            placeholder="请输入税种名称（如：增值税、企业所得税）"
          />
        </el-form-item>
        
        <el-form-item label="税率" prop="tax_rate">
          <el-input-number
            v-model="taxRatePercent"
            :precision="2"
            :min="0"
            :max="100"
            :step="0.01"
            style="width: 100%"
            placeholder="请输入税率（如：13表示13%）"
            @change="handleTaxRateChange"
          />
          <div style="margin-top: 5px; color: #909399; font-size: 12px;">
            输入百分比，如13表示13%，系统会自动转换为小数形式（0.13）
          </div>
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
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import {
  getTaxTypeList,
  createTaxType,
  updateTaxType,
  deleteTaxType
} from '@/api/tax'

const loading = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const dialogFormRef = ref(null)
const currentEditId = ref(null)
const taxRatePercent = ref(0)

const dialogTitle = computed(() => {
  return isEdit.value ? '编辑税种' : '新增税种'
})

const dialogForm = reactive({
  tax_name: '',
  tax_rate: 0
})

const dialogRules = {
  tax_name: [
    { required: true, message: '请输入税种名称', trigger: 'blur' }
  ],
  tax_rate: [
    { required: true, message: '请输入税率', trigger: 'blur' },
    { type: 'number', min: 0, max: 1, message: '税率必须在0-1之间', trigger: 'blur' }
  ]
}

const handleTaxRateChange = (value) => {
  if (value !== null && value !== undefined) {
    dialogForm.tax_rate = value / 100
  }
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await getTaxTypeList()
    if (res.code === 200) {
      tableData.value = res.data || []
    }
  } catch (error) {
    console.error('加载税种列表失败:', error)
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  isEdit.value = false
  currentEditId.value = null
  dialogForm.tax_name = ''
  dialogForm.tax_rate = 0
  taxRatePercent.value = 0
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  currentEditId.value = row.id
  dialogForm.tax_name = row.tax_name
  dialogForm.tax_rate = parseFloat(row.tax_rate) || 0
  taxRatePercent.value = (parseFloat(row.tax_rate) * 100) || 0
  dialogVisible.value = true
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除税种"${row.tax_name}"吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await deleteTaxType(row.id)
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
          const res = await updateTaxType(currentEditId.value, dialogForm)
          if (res.code === 200) {
            ElMessage.success('更新成功')
            dialogVisible.value = false
            await loadData()
          }
        } else {
          const res = await createTaxType(dialogForm)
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
})
</script>

<style scoped>
.tax-type-page {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 600;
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
