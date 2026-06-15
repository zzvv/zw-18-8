<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()" v-if="userStore.isAdmin || userStore.userInfo?.role === 'dispatcher'">新增车辆</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="可用" value="available" />
        <el-option label="出车中" value="on_duty" />
        <el-option label="维修中" value="in_repair" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="plate_no" label="车牌号" width="120" />
      <el-table-column prop="brand" label="品牌" width="100" />
      <el-table-column prop="model" label="型号" width="120" />
      <el-table-column prop="fuel_type" label="燃油类型" width="90" />
      <el-table-column prop="current_mileage" label="当前里程" width="100" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="annual_inspection_date" label="年检日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.annual_inspection_date) }}</template>
      </el-table-column>
      <el-table-column prop="insurance_date" label="保险日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.insurance_date) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">禁用</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑车辆' : '新增车辆'" width="560px">
      <el-form :model="form" label-width="100px">
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="车牌号"><el-input v-model="form.plate_no" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="品牌"><el-input v-model="form.brand" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="型号"><el-input v-model="form.model" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="颜色"><el-input v-model="form.color" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="燃油类型">
              <el-select v-model="form.fuel_type" style="width: 100%">
                <el-option label="汽油" value="汽油" />
                <el-option label="柴油" value="柴油" />
                <el-option label="新能源" value="新能源" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="标准油耗"><el-input v-model="form.fuel_consumption_std" type="number" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="VIN"><el-input v-model="form.vin" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="发动机号"><el-input v-model="form.engine_no" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="初始里程"><el-input v-model="form.initial_mileage" type="number" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="当前里程"><el-input v-model="form.current_mileage" type="number" /></el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="年检日期"><el-date-picker v-model="form.annual_inspection_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" /></el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="保险日期"><el-date-picker v-model="form.insurance_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" /></el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listVehicles, createVehicle, updateVehicle, deleteVehicle } from '../api/vehicle.js'
import { useUserStore } from '../stores/user.js'

const userStore = useUserStore()
const list = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(v => v.status === filterStatus.value)
})

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

function statusText(s) {
  const map = { available: '可用', on_duty: '出车中', in_repair: '维修中' }
  return map[s] || s
}

function statusType(s) {
  const map = { available: 'success', on_duty: 'warning', in_repair: 'danger' }
  return map[s] || 'info'
}

async function load() {
  list.value = await listVehicles()
}

function openDialog(row = null) {
  form.value = row ? { ...row } : { fuel_type: '汽油', fuel_consumption_std: 0, initial_mileage: 0, current_mileage: 0 }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateVehicle(data.id, data)
  } else {
    await createVehicle(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认禁用该车辆？', '提示', { type: 'warning' })
  await deleteVehicle(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
