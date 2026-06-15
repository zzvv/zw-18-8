<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()" v-if="userStore.isAdmin || userStore.userInfo?.role === 'dispatcher'">新增司机</el-button>
    </div>
    <el-table :data="list" size="small" border>
      <el-table-column prop="name" label="姓名" width="100" />
      <el-table-column prop="phone" label="电话" width="130" />
      <el-table-column prop="license_no" label="驾驶证号" width="170" />
      <el-table-column prop="license_type" label="准驾车型" width="90" />
      <el-table-column prop="expiry_date" label="到期日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.expiry_date) }}</template>
      </el-table-column>
      <el-table-column prop="safety_score" label="安全评分" width="90" />
      <el-table-column prop="entry_date" label="入职日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.entry_date) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">禁用</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑司机' : '新增司机'" width="520px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="姓名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="驾驶证号"><el-input v-model="form.license_no" /></el-form-item>
        <el-form-item label="准驾车型"><el-input v-model="form.license_type" /></el-form-item>
        <el-form-item label="领证日期"><el-date-picker v-model="form.issue_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" /></el-form-item>
        <el-form-item label="到期日期"><el-date-picker v-model="form.expiry_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" /></el-form-item>
        <el-form-item label="入职日期"><el-date-picker v-model="form.entry_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listDrivers, createDriver, updateDriver, deleteDriver } from '../api/driver.js'
import { useUserStore } from '../stores/user.js'

const userStore = useUserStore()
const list = ref([])
const dialogVisible = ref(false)
const form = ref({})

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

async function load() {
  list.value = await listDrivers()
}

function openDialog(row = null) {
  form.value = row ? { ...row } : {}
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateDriver(data.id, data)
  } else {
    await createDriver(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认禁用该司机？', '提示', { type: 'warning' })
  await deleteDriver(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
