<template>
  <div class="expense-type-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>费用类型管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增费用类型
          </el-button>
        </div>
      </template>
      
      <el-table
        :data="tableData"
        border
        style="width: 100%"
        v-loading="loading"
      >
        <el-table-column prop="expense_type_name" label="费用类型名称" min-width="200" />
        <el-table-column prop="subject_name" label="关联会计科目" min-width="250">
          <template #default="{ row }">
            {{ row.subject_name || '-' }}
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
        label-width="120px"
      >
        <el-form-item label="费用类型名称" prop="expense_type_name">
          <el-input
            v-model="dialogForm.expense_type_name"
            placeholder="请输入费用类型名称"
          />
        </el-form-item>
        
        <el-form-item label="关联会计科目" prop="subject_id">
          <el-select
            v-model="dialogForm.subject_id"
            placeholder="请选择关联的会计科目"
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
  getExpenseTypeList,
  createExpenseType,
  updateExpenseType,
  deleteExpenseType
} from '@/api/expense'
import { getSubjectList } from '@/api/accountSubject'

const loading = ref(false)
const tableData = ref([])
const subjectOptions = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const dialogFormRef = ref(null)
const currentEditId = ref(null)

const dialogTitle = computed(() => {
  return isEdit.value ? '编辑费用类型' : '新增费用类型'
})

const dialogForm = reactive({
  expense_type_name: '',
  subject_id: null
})

const dialogRules = {
  expense_type_name: [
    { required: true, message: '请输入费用类型名称', trigger: 'blur' }
  ],
  subject_id: [
    { required: true, message: '请选择关联会计科目', trigger: 'change' }
  ]
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await getExpenseTypeList()
    if (res.code === 200) {
      tableData.value = res.data || []
    }
  } catch (error) {
    console.error('加载费用类型列表失败:', error)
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

const handleAdd = () => {
  isEdit.value = false
  currentEditId.value = null
  dialogForm.expense_type_name = ''
  dialogForm.subject_id = null
  dialogVisible.value = true
  loadSubjectOptions()
}

const handleEdit = (row) => {
  isEdit.value = true
  currentEditId.value = row.id
  dialogForm.expense_type_name = row.expense_type_name
  dialogForm.subject_id = row.subject_id
  dialogVisible.value = true
  loadSubjectOptions()
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除费用类型"${row.expense_type_name}"吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await deleteExpenseType(row.id)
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
          const res = await updateExpenseType(currentEditId.value, dialogForm)
          if (res.code === 200) {
            ElMessage.success('更新成功')
            dialogVisible.value = false
            await loadData()
          }
        } else {
          const res = await createExpenseType(dialogForm)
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
.expense-type-page {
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
