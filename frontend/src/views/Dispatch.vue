<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openCreate()">新增调度</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="待派车" value="pending" />
        <el-option label="已派车" value="assigned" />
        <el-option label="进行中" value="in_progress" />
        <el-option label="已完成" value="completed" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="order_no" label="调度单号" width="170" />
      <el-table-column prop="destination" label="目的地" />
      <el-table-column prop="purpose" label="用途" />
      <el-table-column prop="applicant_name" label="申请人" width="100" />
      <el-table-column prop="applicant_dept" label="申请部门" width="120" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="vehicle" label="车辆" width="120">
        <template #default="{ row }">{{ row.vehicle?.plate_no || '-' }}</template>
      </el-table-column>
      <el-table-column prop="driver" label="司机" width="100">
        <template #default="{ row }">{{ row.driver?.name || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="220">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" size="small" text type="primary" @click="openAssign(row)">派车</el-button>
          <el-button v-if="row.status === 'assigned'" size="small" text type="primary" @click="openStart(row)">出车</el-button>
          <el-button v-if="row.status === 'in_progress'" size="small" text type="success" @click="openComplete(row)">还车</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="createVisible" title="新增调度单" width="520px">
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="目的地"><el-input v-model="createForm.destination" /></el-form-item>
        <el-form-item label="用途"><el-input v-model="createForm.purpose" /></el-form-item>
        <el-form-item label="申请人"><el-input v-model="createForm.applicant_name" /></el-form-item>
        <el-form-item label="申请部门"><el-input v-model="createForm.applicant_dept" /></el-form-item>
        <el-form-item label="计划开始">
          <el-date-picker v-model="createForm.planned_start" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="计划结束">
          <el-date-picker v-model="createForm.planned_end" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreate">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="assignVisible" title="派车" width="440px">
      <el-form :model="assignForm" label-width="80px">
        <el-form-item label="车辆">
          <el-select v-model="assignForm.vehicle_id" style="width: 100%">
            <el-option v-for="v in availableVehicles" :key="v.id" :label="v.plate_no" :value="v.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="司机">
          <el-select v-model="assignForm.driver_id" style="width: 100%">
            <el-option v-for="d in drivers" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="assignVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAssign">确认</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="startVisible" title="出车确认" width="400px">
      <el-form :model="startForm" label-width="100px">
        <el-form-item label="当前里程">
          <el-input v-model="startForm.start_mileage" type="number" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="startVisible = false">取消</el-button>
        <el-button type="primary" @click="submitStart">确认出车</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="completeVisible" title="还车确认" width="480px">
      <el-form :model="completeForm" label-width="100px">
        <el-form-item label="结束里程"><el-input v-model="completeForm.end_mileage" type="number" /></el-form-item>
        <el-form-item label="油费"><el-input v-model="completeForm.fuel_cost" type="number" /></el-form-item>
        <el-form-item label="过路费"><el-input v-model="completeForm.toll_cost" type="number" /></el-form-item>
        <el-form-item label="停车费"><el-input v-model="completeForm.parking_cost" type="number" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="completeVisible = false">取消</el-button>
        <el-button type="primary" @click="submitComplete">确认还车</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { listDispatch, createDispatch, assignDispatch, startDispatch, completeDispatch } from '../api/dispatch.js'
import { listVehicles } from '../api/vehicle.js'
import { listDrivers } from '../api/driver.js'

const list = ref([])
const availableVehicles = ref([])
const drivers = ref([])
const filterStatus = ref('')

const createVisible = ref(false)
const createForm = ref({})
const assignVisible = ref(false)
const assignForm = ref({})
const currentAssignId = ref(null)
const startVisible = ref(false)
const startForm = ref({})
const currentStartId = ref(null)
const completeVisible = ref(false)
const completeForm = ref({})
const currentCompleteId = ref(null)

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(d => d.status === filterStatus.value)
})

function statusText(s) {
  const map = { pending: '待派车', assigned: '已派车', in_progress: '进行中', completed: '已完成' }
  return map[s] || s
}
function statusType(s) {
  const map = { pending: 'info', assigned: 'warning', in_progress: 'primary', completed: 'success' }
  return map[s] || 'info'
}

async function load() {
  list.value = await listDispatch()
  const vs = await listVehicles()
  availableVehicles.value = vs.filter(v => v.status === 'available')
  drivers.value = await listDrivers()
}

function openCreate() {
  createForm.value = {}
  createVisible.value = true
}
async function submitCreate() {
  await createDispatch(createForm.value)
  createVisible.value = false
  await load()
}

function openAssign(row) {
  currentAssignId.value = row.id
  assignForm.value = {}
  assignVisible.value = true
}
async function submitAssign() {
  await assignDispatch(currentAssignId.value, assignForm.value)
  assignVisible.value = false
  await load()
}

function openStart(row) {
  currentStartId.value = row.id
  startForm.value = { start_mileage: row.vehicle?.current_mileage || 0 }
  startVisible.value = true
}
async function submitStart() {
  await startDispatch(currentStartId.value, startForm.value)
  startVisible.value = false
  await load()
}

function openComplete(row) {
  currentCompleteId.value = row.id
  completeForm.value = { end_mileage: '', fuel_cost: 0, toll_cost: 0, parking_cost: 0 }
  completeVisible.value = true
}
async function submitComplete() {
  await completeDispatch(currentCompleteId.value, completeForm.value)
  completeVisible.value = false
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
