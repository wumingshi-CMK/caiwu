<template>
  <div class="expense-apply-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>申请报销</span>
        </div>
      </template>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="120px"
        style="max-width: 600px"
      >
        <el-form-item label="费用类型" prop="expense_type_id">
          <el-select
            v-model="form.expense_type_id"
            placeholder="请选择费用类型"
            style="width: 100%"
          >
            <el-option
              v-for="type in expenseTypes"
              :key="type.id"
              :label="type.expense_type_name"
              :value="type.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="报销金额" prop="expense_amount">
          <el-input-number
            v-model.number="form.expense_amount"
            :min="0"
            :precision="2"
            :step="0.01"
            placeholder="请输入报销金额"
            style="width: 100%"
            @change="(value) => {
              console.log('金额输入变化:', value, typeof value)
              form.expense_amount = value
            }"
          />
        </el-form-item>

        <el-form-item label="费用日期" prop="expense_date">
          <el-date-picker
            v-model="form.expense_date"
            type="date"
            placeholder="请选择费用日期"
            format="YYYY年MM月DD日"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="费用说明" prop="expense_description">
          <el-input
            v-model="form.expense_description"
            type="textarea"
            :rows="3"
            placeholder="请输入费用说明"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="submitting">
            提交申请
          </el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 我的申请记录 -->
    <el-card style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>我的申请记录</span>
        </div>
      </template>

      <el-table :data="myApplications" style="width: 100%">
        <el-table-column prop="expense_date" label="申请日期" width="120">
          <template #default="{ row }">
            {{ formatDate(row.expense_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="expense_type_name" label="费用类型" width="120" />
        <el-table-column prop="expense_amount" label="金额" width="120">
          <template #default="{ row }">
            ¥{{ row.expense_amount.toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="说明" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 'pending'"
              size="small"
              type="danger"
              @click="handleCancel(row.id)"
            >
              撤销
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { getExpenseTypes, createExpense, getMyExpenses, cancelExpense } from '@/api/expense'

const userStore = useUserStore()
const formRef = ref()
const submitting = ref(false)
const expenseTypes = ref([])
const myApplications = ref([])

const form = reactive({
  expense_type_id: null,
  expense_amount: null,
  expense_date: '',
  expense_description: ''
})

// 监听表单数据变化，用于调试
watch(() => form.expense_type_id, (val) => {
  console.log('费用类型变化:', val)
})

watch(() => form.expense_amount, (val) => {
  console.log('金额变化:', val, typeof val)
})

watch(() => form.expense_date, (val) => {
  console.log('费用日期变化:', val)
})

watch(() => form.expense_description, (val) => {
  console.log('费用说明变化:', val)
})

const rules = {
  expense_type_id: [
    { required: true, message: '请选择费用类型', trigger: ['change', 'blur'] }
  ],
  expense_amount: [
    { required: true, message: '请输入报销金额', trigger: ['blur', 'change'] },
    {
      validator: (rule, value, callback) => {
        console.log('验证金额:', value, typeof value)
        if (value === null || value === undefined || value === '') {
          callback(new Error('请输入报销金额'))
        } else if (value <= 0) {
          callback(new Error('金额必须大于0'))
        } else {
          callback()
        }
      },
      trigger: ['blur', 'change']
    }
  ],
  expense_date: [
    { required: true, message: '请选择费用日期', trigger: ['change', 'blur'] }
  ],
  expense_description: [
    { required: true, message: '请输入费用说明', trigger: ['blur', 'change'] }
  ]
}

const loadExpenseTypes = async () => {
  try {
    const res = await getExpenseTypes()
    if (res.code === 200) {
      expenseTypes.value = res.data || []
    }
  } catch (error) {
    console.error('加载费用类型失败:', error)
  }
}

const loadMyApplications = async () => {
  try {
    const res = await getMyExpenses()
    if (res.code === 200) {
      myApplications.value = res.data || []
    }
  } catch (error) {
    console.error('加载我的申请记录失败:', error)
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return

  try {
    // 先手动验证，并输出详细信息
    console.log('当前表单数据:', form)
    console.log('表单引用是否存在:', !!formRef.value)

    await formRef.value.validate((valid, fields) => {
      if (!valid) {
        console.log('表单验证失败，错误详情:', fields)
        // 显示具体的错误信息
        for (const field in fields) {
          console.log(`字段 ${field} 的错误:`, fields[field])
        }
        ElMessage.error('请检查表单填写是否正确')
        return false
      }
      console.log('表单验证通过')
      return true
    })

    submitting.value = true

    const res = await createExpense(form)
    if (res.code === 200) {
      ElMessage.success('申请提交成功，等待管理员审核')
      handleReset()
      loadMyApplications()
    } else {
      ElMessage.error(res.message || '提交失败')
    }
  } catch (error) {
    console.error('提交申请失败:', error)
    ElMessage.error(error.response?.data?.message || '提交失败')
  } finally {
    submitting.value = false
  }
}

const handleReset = () => {
  console.log('重置表单')
  if (formRef.value) {
    formRef.value.resetFields()
    console.log('表单字段已重置')
  }
  // 手动重置为默认值，确保表单完全重置
  form.expense_type_id = null
  form.expense_amount = null
  form.expense_date = ''
  form.expense_description = ''
  console.log('表单数据已手动重置:', form)
}

const handleCancel = async (id) => {
  try {
    await ElMessageBox.confirm('确定要撤销此申请吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const res = await cancelExpense(id)
    if (res.code === 200) {
      ElMessage.success('申请已撤销')
      loadMyApplications()
    }
  } catch (error) {
    console.error('撤销申请失败:', error)
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

const getStatusType = (status) => {
  const map = {
    'pending': 'warning',
    'approved': 'success',
    'rejected': 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    'pending': '待审核',
    'approved': '已通过',
    'rejected': '已拒绝'
  }
  return map[status] || '未知'
}

onMounted(() => {
  loadExpenseTypes()
  loadMyApplications()
})
</script>

<style scoped>
.expense-apply-page {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

:deep(.el-form-item) {
  margin-bottom: 24px;
}

:deep(.el-input-number) {
  width: 100%;
}

:deep(.el-input-number .el-input__inner) {
  text-align: left;
}
</style>