<template>
  <div class="account-subject-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>会计科目管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增科目
          </el-button>
        </div>
      </template>
      
      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索科目编码或名称"
          clearable
          style="width: 300px; margin-right: 20px;"
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-radio-group v-model="filterType" @change="handleFilterChange">
          <el-radio-button :label="0">全部</el-radio-button>
          <el-radio-button :label="1">资产类</el-radio-button>
          <el-radio-button :label="2">负债类</el-radio-button>
          <el-radio-button :label="3">权益类</el-radio-button>
          <el-radio-button :label="4">成本类</el-radio-button>
          <el-radio-button :label="5">损益类</el-radio-button>
        </el-radio-group>
      </div>
      
      <!-- 树形表格 -->
      <el-table
        :data="tableData"
        row-key="id"
        :tree-props="{ children: 'children' }"
        border
        style="width: 100%; margin-top: 20px;"
        v-loading="loading"
      >
        <el-table-column prop="subject_code" label="科目编码" width="150" />
        <el-table-column prop="subject_name" label="科目名称" min-width="200" />
        <el-table-column prop="subject_type" label="科目类型" width="120">
          <template #default="{ row }">
            <el-tag :type="getTypeTagType(row.subject_type)">
              {{ getTypeName(row.subject_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="balance_direction" label="余额方向" width="120">
          <template #default="{ row }">
            {{ row.balance_direction === 1 ? '借方' : '贷方' }}
          </template>
        </el-table-column>
        <el-table-column prop="level" label="级别" width="80">
          <template #default="{ row }">
            {{ row.level === 1 ? '一级' : '二级' }}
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
        <el-form-item label="科目编码" prop="subject_code">
          <el-input
            v-model="dialogForm.subject_code"
            placeholder="请输入科目编码"
            :disabled="isEdit"
          />
        </el-form-item>
        
        <el-form-item label="科目名称" prop="subject_name">
          <el-input
            v-model="dialogForm.subject_name"
            placeholder="请输入科目名称"
          />
        </el-form-item>
        
        <el-form-item label="科目类型" prop="subject_type">
          <el-select
            v-model="dialogForm.subject_type"
            placeholder="请选择科目类型"
            style="width: 100%"
          >
            <el-option label="资产类" :value="1" />
            <el-option label="负债类" :value="2" />
            <el-option label="权益类" :value="3" />
            <el-option label="成本类" :value="4" />
            <el-option label="损益类" :value="5" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="余额方向" prop="balance_direction">
          <el-radio-group v-model="dialogForm.balance_direction">
            <el-radio :label="1">借方</el-radio>
            <el-radio :label="2">贷方</el-radio>
          </el-radio-group>
        </el-form-item>
        
        <el-form-item label="父科目" prop="parent_id">
          <el-select
            v-model="dialogForm.parent_id"
            placeholder="选择父科目（一级科目可不选）"
            style="width: 100%"
            clearable
            filterable
          >
            <el-option
              v-for="item in parentOptions"
              :key="item.id"
              :label="`${item.subject_code} - ${item.subject_name}`"
              :value="item.id"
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
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import {
  getSubjectTree,
  createSubject,
  updateSubject,
  deleteSubject,
  getSubjectList
} from '@/api/accountSubject'

const loading = ref(false)
const filterType = ref(0)
const searchKeyword = ref('')
const allTableData = ref([])
const tableData = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const dialogFormRef = ref(null)
const parentOptions = ref([])
const currentEditId = ref(null)

const dialogTitle = computed(() => {
  return isEdit.value ? '编辑科目' : '新增科目'
})

const dialogForm = reactive({
  subject_code: '',
  subject_name: '',
  subject_type: 1,
  balance_direction: 1,
  parent_id: null
})

const dialogRules = {
  subject_code: [
    { required: true, message: '请输入科目编码', trigger: 'blur' }
  ],
  subject_name: [
    { required: true, message: '请输入科目名称', trigger: 'blur' }
  ],
  subject_type: [
    { required: true, message: '请选择科目类型', trigger: 'change' }
  ],
  balance_direction: [
    { required: true, message: '请选择余额方向', trigger: 'change' }
  ]
}

const getTypeName = (type) => {
  const types = {
    1: '资产类',
    2: '负债类',
    3: '权益类',
    4: '成本类',
    5: '损益类'
  }
  return types[type] || ''
}

const getTypeTagType = (type) => {
  const types = {
    1: 'success',
    2: 'warning',
    3: 'info',
    4: '',
    5: 'danger'
  }
  return types[type] || ''
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await getSubjectTree()
    if (res.code === 200) {
      allTableData.value = res.data || []
      applyFilters()
    }
  } catch (error) {
    console.error('加载科目列表失败:', error)
  } finally {
    loading.value = false
  }
}

const applyFilters = () => {
  let filtered = [...allTableData.value]
  
  // 按类型筛选
  if (filterType.value !== 0) {
    const filterByType = (items) => {
      return items.filter(item => {
        if (item.subject_type !== filterType.value) {
          return false
        }
        if (item.children) {
          item.children = filterByType(item.children)
          return item.children.length > 0 || item.subject_type === filterType.value
        }
        return true
      }).map(item => {
        if (item.children) {
          return { ...item, children: filterByType(item.children) }
        }
        return item
      })
    }
    filtered = filterByType(filtered)
  }
  
  // 按关键词搜索
  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    const filterByKeyword = (items) => {
      return items.filter(item => {
        const match = item.subject_code.toLowerCase().includes(keyword) || 
                     item.subject_name.toLowerCase().includes(keyword)
        if (item.children) {
          item.children = filterByKeyword(item.children)
          return match || item.children.length > 0
        }
        return match
      }).map(item => {
        if (item.children) {
          return { ...item, children: filterByKeyword(item.children) }
        }
        return item
      })
    }
    filtered = filterByKeyword(filtered)
  }
  
  tableData.value = filtered
}

const handleSearch = () => {
  applyFilters()
}

const loadParentOptions = async () => {
  try {
    const res = await getSubjectList()
    if (res.code === 200) {
      // 只显示一级科目作为父科目选项
      parentOptions.value = res.data.filter(item => item.level === 1) || []
    }
  } catch (error) {
    console.error('加载父科目选项失败:', error)
  }
}

const handleFilterChange = () => {
  applyFilters()
}

const handleAdd = () => {
  isEdit.value = false
  currentEditId.value = null
  dialogForm.subject_code = ''
  dialogForm.subject_name = ''
  dialogForm.subject_type = 1
  dialogForm.balance_direction = 1
  dialogForm.parent_id = null
  dialogVisible.value = true
  loadParentOptions()
}

const handleEdit = (row) => {
  isEdit.value = true
  currentEditId.value = row.id
  dialogForm.subject_code = row.subject_code
  dialogForm.subject_name = row.subject_name
  dialogForm.subject_type = row.subject_type
  dialogForm.balance_direction = row.balance_direction
  dialogForm.parent_id = row.parent_id
  dialogVisible.value = true
  loadParentOptions()
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除科目"${row.subject_name}"吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await deleteSubject(row.id)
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
        const data = {
          subject_name: dialogForm.subject_name,
          subject_type: dialogForm.subject_type,
          balance_direction: dialogForm.balance_direction
        }
        
        if (isEdit.value) {
          const res = await updateSubject(currentEditId.value, data)
          if (res.code === 200) {
            ElMessage.success('更新成功')
            dialogVisible.value = false
            await loadData()
          }
        } else {
          // 新增
          const res = await createSubject({
            subject_code: dialogForm.subject_code,
            subject_name: dialogForm.subject_name,
            subject_type: dialogForm.subject_type,
            balance_direction: dialogForm.balance_direction,
            parent_id: dialogForm.parent_id
          })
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
.account-subject-page {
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
}

.filter-bar :deep(.el-radio-button__inner) {
  transition: all 0.3s ease;
}

.filter-bar :deep(.el-radio-button__inner:hover) {
  color: #409eff;
}

.filter-bar :deep(.el-radio-button.is-active .el-radio-button__inner) {
  background-color: #409eff;
  border-color: #409eff;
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
