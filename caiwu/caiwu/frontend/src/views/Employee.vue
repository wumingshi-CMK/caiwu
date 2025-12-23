<template>
  <div class="employee-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>员工管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增员工
          </el-button>
        </div>
      </template>

        <el-table
        :data="tableData"
        border
        style="width: 100%"
        v-loading="loading"
      >
        <el-table-column prop="employee_id" label="员工ID" width="80" />
        <el-table-column prop="employee_name" label="姓名" min-width="100" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="email" label="邮箱" width="180" />
        <el-table-column prop="department" label="部门" width="120" />
        <el-table-column prop="position" label="职位" width="120" />
        <el-table-column prop="contact_phone" label="联系电话" width="130" />
        <el-table-column prop="updated_at" label="更新时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="roles" label="角色" width="150">
          <template #default="{ row }">
            <el-tag
              v-for="role in row.roles"
              :key="role.id"
              size="small"
              style="margin-right: 5px"
            >
              {{ role.role_name }}
            </el-tag>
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
              type="success"
              link
              size="small"
              @click="handleRoles(row)"
            >
              分配角色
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
        <el-form-item label="姓名" prop="employee_name">
          <el-input
            v-model="employee_name"
            placeholder="请输入员工姓名"
          />
        </el-form-item>

        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="username"
            placeholder="请输入用户名（用于登录）"
            :disabled="isEdit"
          />
        </el-form-item>

        <el-form-item label="邮箱" prop="email">
          <el-input
            v-model="email"
            placeholder="请输入邮箱地址"
          />
        </el-form-item>

        <el-form-item label="部门" prop="department">
          <el-input
            v-model="department"
            placeholder="请输入部门"
          />
        </el-form-item>

        <el-form-item label="职位" prop="position">
          <el-input
            v-model="position"
            placeholder="请输入职位"
          />
        </el-form-item>

        <el-form-item label="联系电话" prop="contact_phone">
          <el-input
            v-model="contact_phone"
            placeholder="请输入联系电话"
          />
        </el-form-item>

        <el-form-item v-if="!isEdit" label="初始密码">
          <el-input
            value="123456"
            disabled
            placeholder="默认密码为123456"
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

    <!-- 角色分配对话框 -->
    <el-dialog
      v-model="roleDialogVisible"
      title="分配角色"
      width="500px"
      @close="handleRoleDialogClose"
    >
      <div v-if="currentUser">
        <p style="margin-bottom: 20px">为用户 <strong>{{ currentUser.employee_name }}</strong> 分配角色：</p>
        <el-checkbox-group v-model="selectedRoles">
          <el-checkbox
            v-for="role in availableRoles"
            :key="role.id"
            :label="role.id"
            style="display: block; margin-bottom: 10px"
          >
            <div>
              <strong>{{ role.role_name }}</strong>
              <span style="color: #666; margin-left: 10px">{{ role.description }}</span>
            </div>
          </el-checkbox>
        </el-checkbox-group>
      </div>

      <template #footer>
        <el-button @click="roleDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="roleSubmitLoading" @click="handleRoleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import {
  getEmployeeList,
  createEmployee,
  updateEmployee,
  deleteEmployee
} from '@/api/employee'
import {
  getUserRoles,
  assignUserRoles,
  listRoles
} from '@/api/permission'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const loading = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const roleDialogVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const roleSubmitLoading = ref(false)
const dialogFormRef = ref(null)
const currentUser = ref(null)
const availableRoles = ref([])
const selectedRoles = ref([])
const currentEditId = ref(null)

const dialogTitle = computed(() => {
  return isEdit.value ? '编辑员工' : '新增员工'
})

const employee_name = ref('')
const username = ref('')
const email = ref('')
const department = ref('')
const position = ref('')
const contact_phone = ref('')

const dialogForm = computed(() => ({
  employee_name: employee_name.value,
  username: username.value,
  email: email.value,
  department: department.value,
  position: position.value,
  contact_phone: contact_phone.value
}))

const dialogRules = {
  employee_name: [
    { required: true, message: '请输入员工姓名', trigger: ['blur', 'change'] }
  ],
  username: [
    { required: true, message: '请输入用户名', trigger: ['blur', 'change'] },
    { min: 3, max: 20, message: '用户名长度为3-20个字符', trigger: ['blur', 'change'] }
  ],
  email: [
    { required: true, message: '请输入邮箱地址', trigger: ['blur', 'change'] },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: ['blur', 'change'] }
  ]
}

const loadUsers = async () => {
  loading.value = true
  try {
    const res = await getEmployeeList()  // 修复：使用正确的API函数
    if (res.code === 200) {
      tableData.value = res.data || []
      console.log('员工列表数据:', res.data)
    }
  } catch (error) {
    console.error('加载用户列表失败:', error)
  } finally {
    loading.value = false
  }
}

const loadRoles = async () => {
  try {
    const res = await listRoles()
    if (res.code === 200) {
      availableRoles.value = res.data || []
    }
  } catch (error) {
    console.error('加载角色列表失败:', error)
  }
}

const handleAdd = () => {
  isEdit.value = false
  currentEditId.value = null
  // 重置表单数据
  employee_name.value = ''
  username.value = ''
  email.value = ''
  department.value = ''
  position.value = ''
  contact_phone.value = ''
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  currentEditId.value = row.employee_id  // 使用employee_id而不是id
  // 设置表单数据
  employee_name.value = row.employee_name || ''
  username.value = row.username || ''
  email.value = row.email || ''
  department.value = row.department || ''
  position.value = row.position || ''
  contact_phone.value = row.contact_phone || ''
  dialogVisible.value = true
}

const handleRoles = async (row) => {
  currentUser.value = row
  selectedRoles.value = []

  // 获取用户当前角色
  try {
    const res = await getUserRoles(row.user_id)  // 使用user_id
    if (res.code === 200) {
      selectedRoles.value = (res.data.roles || []).map(role => role.id)
    }
  } catch (error) {
    console.error('获取用户角色失败:', error)
  }

  roleDialogVisible.value = true
}

const handleRoleSubmit = async () => {
  if (!currentUser.value) return

  roleSubmitLoading.value = true
  try {
    const res = await assignUserRoles(currentUser.value.user_id, selectedRoles.value)  // 使用user_id
    if (res.code === 200) {
      ElMessage.success('角色分配成功')
      roleDialogVisible.value = false
      await loadUsers()
    }
  } catch (error) {
    console.error('角色分配失败:', error)
  } finally {
    roleSubmitLoading.value = false
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除员工"${row.employee_name}"吗？此操作不可恢复！`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    const res = await deleteEmployee(row.employee_id)  // 使用employee_id
    if (res.code === 200) {
      ElMessage.success('删除成功')
      await loadUsers()
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}

const handleDialogSubmit = async () => {
  if (!dialogFormRef.value) return

  await dialogFormRef.value.validate(async (valid, fields) => {
    if (!valid) {
      console.log('表单验证失败:', fields)
      return
    }

    submitLoading.value = true
    try {
      // 构建提交数据
      const submitData = {
        employee_name: employee_name.value,
        username: username.value,
        email: email.value,
        department: department.value,
        position: position.value,
        contact_phone: contact_phone.value
      }

      console.log('提交的数据:', submitData)

      if (isEdit.value) {
        const res = await updateEmployee(currentEditId.value, submitData)
        if (res.code === 200) {
          ElMessage.success('更新成功')
          dialogVisible.value = false
          await loadUsers()
        } else {
          ElMessage.error(res.message || '更新失败')
        }
      } else {
        const res = await createEmployee(submitData)
        if (res.code === 200) {
          ElMessage.success('创建成功，默认密码为123456')
          dialogVisible.value = false
          await loadUsers()
        } else {
          ElMessage.error(res.message || '创建失败')
        }
      }
    } catch (error) {
      console.error('提交失败:', error)
      ElMessage.error(error.response?.data?.message || '操作失败')
    } finally {
      submitLoading.value = false
    }
  })
}

const handleDialogClose = () => {
  if (dialogFormRef.value) {
    dialogFormRef.value.resetFields()
  }
  // 重置表单数据
  employee_name.value = ''
  username.value = ''
  email.value = ''
  department.value = ''
  position.value = ''
  contact_phone.value = ''
}

const handleRoleDialogClose = () => {
  currentUser.value = null
  selectedRoles.value = []
}

const formatDateTime = (dateTimeStr) => {
  if (!dateTimeStr) return ''
  const date = new Date(dateTimeStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`
}

onMounted(() => {
  loadUsers()
  loadRoles()
})
</script>

<style scoped>
.employee-page {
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

:deep(.el-checkbox-group) {
  max-height: 300px;
  overflow-y: auto;
}
</style>