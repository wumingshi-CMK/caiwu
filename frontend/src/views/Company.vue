<template>
  <div class="company-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>企业信息</span>
        </div>
      </template>
      
      <!-- 已初始化：显示信息 -->
      <div v-if="companyInfo">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="企业名称">{{ companyInfo.company_name }}</el-descriptions-item>
          <el-descriptions-item label="会计期间类型">
            {{ companyInfo.period_type === 1 ? '自然年' : '自定义' }}
          </el-descriptions-item>
          <el-descriptions-item label="开始日期">{{ formatDate(companyInfo.period_start_date) }}</el-descriptions-item>
          <el-descriptions-item label="结束日期">{{ formatDate(companyInfo.period_end_date) }}</el-descriptions-item>
          <el-descriptions-item label="默认币种">{{ companyInfo.default_currency }}</el-descriptions-item>
        </el-descriptions>
        <el-alert
          type="info"
          :closable="false"
          style="margin-top: 20px;"
        >
          企业信息提交后不可修改
        </el-alert>
      </div>
      
      <!-- 未初始化：显示表单 -->
      <div v-else>
        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-width="120px"
          class="init-form"
        >
          <el-form-item label="企业名称" prop="company_name">
            <el-input
              v-model="form.company_name"
              placeholder="请输入企业名称"
              clearable
            />
          </el-form-item>
          
          <el-form-item label="会计期间类型" prop="period_type">
            <el-radio-group v-model="form.period_type">
              <el-radio :label="1">自然年</el-radio>
              <el-radio :label="2">自定义</el-radio>
            </el-radio-group>
          </el-form-item>
          
          <el-form-item label="开始日期" prop="period_start_date">
            <el-date-picker
              v-model="form.period_start_date"
              type="date"
              placeholder="选择开始日期"
              value-format="YYYY-MM-DD"
              format="YYYY年MM月DD日"
              style="width: 100%"
            />
          </el-form-item>
          
          <el-form-item label="结束日期" prop="period_end_date">
            <el-date-picker
              v-model="form.period_end_date"
              type="date"
              placeholder="选择结束日期"
              value-format="YYYY-MM-DD"
              format="YYYY年MM月DD日"
              style="width: 100%"
            />
          </el-form-item>
          
          <el-form-item label="默认币种" prop="default_currency">
            <el-select
              v-model="form.default_currency"
              placeholder="请选择币种"
              style="width: 100%"
            >
              <el-option label="人民币 (CNY)" value="CNY" />
              <el-option label="美元 (USD)" value="USD" />
              <el-option label="欧元 (EUR)" value="EUR" />
            </el-select>
          </el-form-item>
          
          <el-form-item>
            <el-button
              type="primary"
              :loading="loading"
              @click="handleSubmit"
            >
              提交初始化
            </el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getCompanyInfo, initCompany } from '@/api/company'

const formRef = ref(null)
const companyInfo = ref(null)
const loading = ref(false)

const form = reactive({
  company_name: '',
  period_type: 1,
  period_start_date: '',
  period_end_date: '',
  default_currency: 'CNY'
})

const validateEndDate = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请选择结束日期'))
  } else if (form.period_start_date && value < form.period_start_date) {
    callback(new Error('结束日期不能早于开始日期'))
  } else {
    callback()
  }
}

const rules = {
  company_name: [
    { required: true, message: '请输入企业名称', trigger: 'blur' }
  ],
  period_type: [
    { required: true, message: '请选择会计期间类型', trigger: 'change' }
  ],
  period_start_date: [
    { required: true, message: '请选择开始日期', trigger: 'change' }
  ],
  period_end_date: [
    { required: true, validator: validateEndDate, trigger: 'change' }
  ],
  default_currency: [
    { required: true, message: '请选择默认币种', trigger: 'change' }
  ]
}

const loadCompanyInfo = async () => {
  try {
    const res = await getCompanyInfo()
    if (res.code === 200) {
      companyInfo.value = res.data
    }
  } catch (error) {
    // 404错误（企业信息未初始化）不显示错误提示
    if (error.message && !error.message.includes('未初始化')) {
      console.error('加载企业信息失败:', error)
    }
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const res = await initCompany(form)
        if (res.code === 200) {
          ElMessage.success('企业信息初始化成功')
          await loadCompanyInfo()
        }
      } catch (error) {
        console.error('初始化失败:', error)
      } finally {
        loading.value = false
      }
    }
  })
}

const handleReset = () => {
  if (formRef.value) {
    formRef.value.resetFields()
    form.period_type = 1
    form.default_currency = 'CNY'
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  // 处理可能是Date对象或字符串的情况
  const date = typeof dateStr === 'string' ? new Date(dateStr) : dateStr
  if (isNaN(date.getTime())) {
    // 如果解析失败，尝试直接格式化字符串（YYYY-MM-DD格式）
    if (typeof dateStr === 'string' && /^\d{4}-\d{2}-\d{2}/.test(dateStr)) {
      const [year, month, day] = dateStr.split('-')
      return `${year}年${month}月${day}日`
    }
    return dateStr
  }
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}年${month}月${day}日`
}

onMounted(() => {
  loadCompanyInfo()
})
</script>

<style scoped>
.company-page {
  padding: 0;
}

.card-header {
  font-size: 16px;
  font-weight: 600;
}

.init-form {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px 0;
}

.init-form :deep(.el-form-item) {
  margin-bottom: 22px;
}

.init-form :deep(.el-input),
.init-form :deep(.el-select) {
  transition: all 0.3s ease;
}

.init-form :deep(.el-input__wrapper:hover),
.init-form :deep(.el-select:hover .el-input__wrapper) {
  box-shadow: 0 0 0 1px #409eff inset;
}

.init-form :deep(.el-button) {
  transition: all 0.3s ease;
}

.init-form :deep(.el-button--primary:hover) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.4);
}

.init-form :deep(.el-button--primary:active) {
  transform: translateY(0);
}
</style>
