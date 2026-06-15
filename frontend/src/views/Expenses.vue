<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增费用</el-button>
      <el-select v-model="filterType" placeholder="费用类型" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="加油" value="加油" />
        <el-option label="维修" value="维修" />
        <el-option label="保险" value="保险" />
        <el-option label="过路费" value="过路费" />
        <el-option label="停车费" value="停车费" />
        <el-option label="其他" value="其他" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="vehicle" label="车辆" width="120">
        <template #default="{ row }">{{ row.vehicle?.plate_no || '-' }}</template>
      </el-table-column>
      <el-table-column prop="expense_type" label="费用类型" width="100" />
      <el-table-column prop="amount" label="金额" width="100">
        <template #default="{ row }">¥{{ row.amount }}</template>
      </el-table-column>
      <el-table-column prop="date" label="日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.date) }}</template>
      </el-table-column>
      <el-table-column prop="mileage" label="里程" width="100" />
      <el-table-column prop="remark" label="备注" />
    </el-table>

    <el-dialog v-model="dialogVisible" title="新增费用" width="480px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="车辆">
          <el-select v-model="form.vehicle_id" style="width: 100%">
            <el-option v-for="v in vehicles" :key="v.id" :label="v.plate_no" :value="v.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="费用类型">
          <el-select v-model="form.expense_type" style="width: 100%">
            <el-option label="加油" value="加油" />
            <el-option label="维修" value="维修" />
            <el-option label="保险" value="保险" />
            <el-option label="过路费" value="过路费" />
            <el-option label="停车费" value="停车费" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="金额"><el-input v-model="form.amount" type="number" /></el-form-item>
        <el-form-item label="日期">
          <el-date-picker v-model="form.date" type="date" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="里程"><el-input v-model="form.mileage" type="number" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="form.remark" type="textarea" :rows="2" /></el-form-item>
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
import { listExpenses, createExpense } from '../api/expense.js'
import { listVehicles } from '../api/vehicle.js'

const list = ref([])
const vehicles = ref([])
const filterType = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  if (!filterType.value) return list.value
  return list.value.filter(e => e.expense_type === filterType.value)
})

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

async function load() {
  list.value = await listExpenses()
  vehicles.value = await listVehicles()
}

function openDialog() {
  form.value = {}
  dialogVisible.value = true
}

async function submit() {
  await createExpense(form.value)
  dialogVisible.value = false
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
