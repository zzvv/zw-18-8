<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()" v-if="userStore.isAdmin || userStore.userInfo?.role === 'dispatcher'">新增维保</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="计划中" value="scheduled" />
        <el-option label="已完成" value="completed" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="vehicle" label="车辆" width="120">
        <template #default="{ row }">{{ row.vehicle?.plate_no || '-' }}</template>
      </el-table-column>
      <el-table-column prop="maintenance_type" label="维保类型" width="120" />
      <el-table-column prop="scheduled_date" label="计划日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.scheduled_date) }}</template>
      </el-table-column>
      <el-table-column prop="actual_date" label="实际日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.actual_date) }}</template>
      </el-table-column>
      <el-table-column prop="mileage" label="里程" width="100" />
      <el-table-column prop="cost" label="费用" width="100">
        <template #default="{ row }">¥{{ row.cost }}</template>
      </el-table-column>
      <el-table-column prop="provider" label="服务商" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 'completed' ? 'success' : 'info'" size="small">{{ row.status === 'completed' ? '已完成' : '计划中' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button v-if="row.status === 'scheduled'" size="small" text type="success" @click="complete(row.id)">完成</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="新增维保记录" width="520px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="车辆">
          <el-select v-model="form.vehicle_id" style="width: 100%">
            <el-option v-for="v in vehicles" :key="v.id" :label="v.plate_no" :value="v.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="维保类型"><el-input v-model="form.maintenance_type" /></el-form-item>
        <el-form-item label="计划日期">
          <el-date-picker v-model="form.scheduled_date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="里程"><el-input v-model="form.mileage" type="number" /></el-form-item>
        <el-form-item label="预估费用"><el-input v-model="form.cost" type="number" /></el-form-item>
        <el-form-item label="服务商"><el-input v-model="form.provider" /></el-form-item>
        <el-form-item label="内容"><el-input v-model="form.content" type="textarea" :rows="2" /></el-form-item>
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
import { ElMessage } from 'element-plus'
import { listMaintenance, createMaintenance, completeMaintenance } from '../api/maintenance.js'
import { listVehicles } from '../api/vehicle.js'
import { useUserStore } from '../stores/user.js'

const userStore = useUserStore()
const list = ref([])
const vehicles = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(m => m.status === filterStatus.value)
})

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

async function load() {
  list.value = await listMaintenance()
  vehicles.value = await listVehicles()
}

function openDialog() {
  form.value = {}
  dialogVisible.value = true
}

async function submit() {
  await createMaintenance(form.value)
  dialogVisible.value = false
  await load()
}

async function complete(id) {
  await completeMaintenance(id)
  ElMessage.success('维保已完成')
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
