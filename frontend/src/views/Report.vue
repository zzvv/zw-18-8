<template>
  <div class="report-page">
    <el-card class="filter-card" shadow="never">
      <el-form :inline="true" :model="filters" class="filter-form">
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="width: 280px"
          />
        </el-form-item>
        <el-form-item label="车辆">
          <el-select v-model="filters.vehicle_id" placeholder="全部车辆" clearable style="width: 160px">
            <el-option v-for="v in filterOptions.vehicles" :key="v.id" :label="v.plate_no" :value="v.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="司机">
          <el-select v-model="filters.driver_id" placeholder="全部司机" clearable style="width: 140px">
            <el-option v-for="d in filterOptions.drivers" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="部门">
          <el-select v-model="filters.department" placeholder="全部部门" clearable style="width: 140px">
            <el-option v-for="dept in filterOptions.departments" :key="dept" :label="dept" :value="dept" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadReport">查询</el-button>
          <el-button @click="resetFilters">重置</el-button>
          <el-button type="success" @click="handleExport">
            <el-icon><Download /></el-icon>导出CSV
          </el-button>
        </el-form-item>
      </el-form>
      <el-alert v-if="reportData.scope_note" :title="reportData.scope_note" type="info" :closable="false" show-icon />
    </el-card>

    <el-row :gutter="16" class="summary-row">
      <el-col :span="4" v-for="card in summaryCards" :key="card.label">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value" :style="{ color: card.color }">{{ card.value }}</div>
          <div class="stat-label">{{ card.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-tabs v-model="activeTab" class="report-tabs">
      <el-tab-pane label="按车辆统计" name="vehicle">
        <el-table :data="reportData.vehicle_stats" size="small" border show-summary :summary-method="vehicleSummary" max-height="480">
          <el-table-column prop="plate_no" label="车牌号" width="120" fixed />
          <el-table-column label="品牌/型号" width="140">
            <template #default="{ row }">{{ [row.brand, row.model].filter(Boolean).join(' ') || '-' }}</template>
          </el-table-column>
          <el-table-column prop="fuel_type" label="燃料" width="80" />
          <el-table-column prop="dispatch_count" label="调度次数" width="90" sortable />
          <el-table-column prop="total_mileage" label="总里程(km)" width="110" sortable>
            <template #default="{ row }">{{ row.total_mileage.toLocaleString() }}</template>
          </el-table-column>
          <el-table-column prop="fuel_cost" label="油费(元)" width="100" sortable>
            <template #default="{ row }">¥{{ row.fuel_cost.toFixed(2) }}</template>
          </el-table-column>
          <el-table-column prop="toll_cost" label="过路费(元)" width="110" sortable>
            <template #default="{ row }">¥{{ row.toll_cost.toFixed(2) }}</template>
          </el-table-column>
          <el-table-column prop="parking_cost" label="停车费(元)" width="110" sortable>
            <template #default="{ row }">¥{{ row.parking_cost.toFixed(2) }}</template>
          </el-table-column>
          <template v-if="includeVehicleLevelCost">
            <el-table-column prop="maintenance_cost" label="维保费用(元)" width="120" sortable>
              <template #default="{ row }">¥{{ row.maintenance_cost.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="repair_expense" label="维修费(元)" width="110" sortable>
              <template #default="{ row }">¥{{ row.repair_expense.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="insurance_expense" label="保险费(元)" width="110" sortable>
              <template #default="{ row }">¥{{ row.insurance_expense.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="other_expense" label="其他费用(元)" width="110" sortable>
              <template #default="{ row }">¥{{ row.other_expense.toFixed(2) }}</template>
            </el-table-column>
          </template>
          <el-table-column prop="total_cost" label="总费用(元)" width="120" sortable>
            <template #default="{ row }"><span class="cost-total">¥{{ row.total_cost.toFixed(2) }}</span></template>
          </el-table-column>
          <el-table-column label="关联司机" min-width="120">
            <template #default="{ row }">{{ row.drivers.join('、') || '-' }}</template>
          </el-table-column>
          <el-table-column label="关联部门" min-width="120">
            <template #default="{ row }">{{ row.departments.join('、') || '-' }}</template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="按司机统计" name="driver">
        <el-table :data="reportData.driver_stats" size="small" border show-summary :summary-method="driverSummary" max-height="480">
          <el-table-column prop="name" label="司机" width="100" fixed />
          <el-table-column prop="phone" label="电话" width="130" />
          <el-table-column prop="dispatch_count" label="调度次数" width="90" sortable />
          <el-table-column prop="total_mileage" label="总里程(km)" width="110" sortable>
            <template #default="{ row }">{{ row.total_mileage.toLocaleString() }}</template>
          </el-table-column>
          <el-table-column prop="fuel_cost" label="油费(元)" width="100" sortable>
            <template #default="{ row }">¥{{ row.fuel_cost.toFixed(2) }}</template>
          </el-table-column>
          <el-table-column prop="toll_cost" label="过路费(元)" width="100" sortable>
            <template #default="{ row }">¥{{ row.toll_cost.toFixed(2) }}</template>
          </el-table-column>
          <el-table-column prop="parking_cost" label="停车费(元)" width="100" sortable>
            <template #default="{ row }">¥{{ row.parking_cost.toFixed(2) }}</template>
          </el-table-column>
          <template v-if="includeVehicleLevelCost">
            <el-table-column prop="maintenance_cost" label="维保费用(元)" width="110" sortable>
              <template #default="{ row }">¥{{ row.maintenance_cost.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="repair_expense" label="维修费(元)" width="100" sortable>
              <template #default="{ row }">¥{{ row.repair_expense.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="insurance_expense" label="保险费(元)" width="100" sortable>
              <template #default="{ row }">¥{{ row.insurance_expense.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="other_expense" label="其他费用(元)" width="100" sortable>
              <template #default="{ row }">¥{{ row.other_expense.toFixed(2) }}</template>
            </el-table-column>
          </template>
          <el-table-column prop="total_cost" label="总费用(元)" width="110" sortable>
            <template #default="{ row }"><span class="cost-total">¥{{ row.total_cost.toFixed(2) }}</span></template>
          </el-table-column>
          <el-table-column label="驾驶车辆" min-width="160">
            <template #default="{ row }">{{ row.vehicles.join('、') || '-' }}</template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="按部门统计" name="department">
        <el-table :data="reportData.department_stats" size="small" border show-summary :summary-method="deptSummary" max-height="480">
          <el-table-column prop="department" label="部门" width="140" fixed />
          <el-table-column prop="dispatch_count" label="调度次数" width="90" sortable />
          <el-table-column prop="total_mileage" label="总里程(km)" width="110" sortable>
            <template #default="{ row }">{{ row.total_mileage.toLocaleString() }}</template>
          </el-table-column>
          <el-table-column prop="fuel_cost" label="油费(元)" width="100" sortable>
            <template #default="{ row }">¥{{ row.fuel_cost.toFixed(2) }}</template>
          </el-table-column>
          <el-table-column prop="toll_cost" label="过路费(元)" width="100" sortable>
            <template #default="{ row }">¥{{ row.toll_cost.toFixed(2) }}</template>
          </el-table-column>
          <el-table-column prop="parking_cost" label="停车费(元)" width="100" sortable>
            <template #default="{ row }">¥{{ row.parking_cost.toFixed(2) }}</template>
          </el-table-column>
          <template v-if="includeVehicleLevelCost">
            <el-table-column prop="maintenance_cost" label="维保费用(元)" width="110" sortable>
              <template #default="{ row }">¥{{ row.maintenance_cost.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="repair_expense" label="维修费(元)" width="100" sortable>
              <template #default="{ row }">¥{{ row.repair_expense.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="insurance_expense" label="保险费(元)" width="100" sortable>
              <template #default="{ row }">¥{{ row.insurance_expense.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="other_expense" label="其他费用(元)" width="100" sortable>
              <template #default="{ row }">¥{{ row.other_expense.toFixed(2) }}</template>
            </el-table-column>
          </template>
          <el-table-column prop="total_cost" label="总费用(元)" width="110" sortable>
            <template #default="{ row }"><span class="cost-total">¥{{ row.total_cost.toFixed(2) }}</span></template>
          </el-table-column>
          <el-table-column label="使用车辆" min-width="160">
            <template #default="{ row }">{{ row.vehicles.join('、') || '-' }}</template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="费用构成" name="chart">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-card title="费用构成">
              <div ref="pieChartRef" style="height: 360px;"></div>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card title="单车费用对比">
              <div ref="barChartRef" style="height: 360px;"></div>
            </el-card>
          </el-col>
        </el-row>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { Download } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { getVehicleOperationsReport, getExportUrl } from '../api/report.js'

const dateRange = ref([])
const filters = ref({
  vehicle_id: null,
  driver_id: null,
  department: null,
})
const filterOptions = ref({ vehicles: [], drivers: [], departments: [] })
const reportData = ref({
  summary: {}, vehicle_stats: [], driver_stats: [], department_stats: [],
  include_vehicle_level_cost: true, scope_note: '',
})
const activeTab = ref('vehicle')
const pieChartRef = ref(null)
const barChartRef = ref(null)
let pieChart = null
let barChart = null

const includeVehicleLevelCost = computed(() => reportData.value.include_vehicle_level_cost !== false)

const summaryCards = computed(() => {
  const s = reportData.value.summary || {}
  const cards = [
    { label: '涉及车辆', value: s.total_vehicles || 0, color: '#409eff' },
    { label: '调度次数', value: s.total_dispatches || 0, color: '#67c23a' },
    { label: '总里程(km)', value: (s.total_mileage || 0).toLocaleString(), color: '#e6a23c' },
    { label: '油费合计', value: '¥' + (s.total_fuel_cost || 0).toFixed(2), color: '#f56c6c' },
  ]
  if (includeVehicleLevelCost.value) {
    cards.push({ label: '维保合计', value: '¥' + (s.total_maintenance_cost || 0).toFixed(2), color: '#909399' })
  }
  cards.push({ label: '总费用', value: '¥' + (s.total_cost || 0).toFixed(2), color: '#f56c6c' })
  while (cards.length < 6) {
    cards.splice(cards.length - 1, 0, { label: '-', value: '-', color: '#c0c4cc' })
  }
  return cards
})

function getParams() {
  const p = {}
  if (dateRange.value && dateRange.value.length === 2) {
    p.start_date = dateRange.value[0]
    p.end_date = dateRange.value[1]
  }
  if (filters.value.vehicle_id) p.vehicle_id = filters.value.vehicle_id
  if (filters.value.driver_id) p.driver_id = filters.value.driver_id
  if (filters.value.department) p.department = filters.value.department
  return p
}

async function loadReport() {
  const params = getParams()
  const data = await getVehicleOperationsReport(params)
  reportData.value = data
  filterOptions.value = data.filters || { vehicles: [], drivers: [], departments: [] }
  if (activeTab.value === 'chart') {
    await nextTick()
    renderCharts()
  }
}

function resetFilters() {
  dateRange.value = []
  filters.value = { vehicle_id: null, driver_id: null, department: null }
  loadReport()
}

function handleExport() {
  const params = getParams()
  const url = getExportUrl(params)
  const link = document.createElement('a')
  link.href = url
  link.click()
  ElMessage.success('导出已开始')
}

function vehicleSummary({ columns, data }) {
  const sums = []
  columns.forEach((col, idx) => {
    if (idx === 0) { sums[idx] = '合计'; return }
    const baseFields = ['dispatch_count', 'total_mileage', 'fuel_cost', 'toll_cost', 'parking_cost', 'total_cost']
    const extraFields = includeVehicleLevelCost.value
      ? ['maintenance_cost', 'repair_expense', 'insurance_expense', 'other_expense']
      : []
    const fields = [...baseFields, ...extraFields]
    if (fields.includes(col.property)) {
      const val = data.reduce((prev, curr) => prev + (Number(curr[col.property]) || 0), 0)
      sums[idx] = col.property === 'total_mileage' || col.property === 'dispatch_count'
        ? val.toLocaleString()
        : '¥' + val.toFixed(2)
    } else {
      sums[idx] = ''
    }
  })
  return sums
}

function driverSummary({ columns, data }) {
  const sums = []
  columns.forEach((col, idx) => {
    if (idx === 0) { sums[idx] = '合计'; return }
    const baseFields = ['dispatch_count', 'total_mileage', 'fuel_cost', 'toll_cost', 'parking_cost', 'total_cost']
    const extraFields = includeVehicleLevelCost.value
      ? ['maintenance_cost', 'repair_expense', 'insurance_expense', 'other_expense']
      : []
    const fields = [...baseFields, ...extraFields]
    if (fields.includes(col.property)) {
      const val = data.reduce((prev, curr) => prev + (Number(curr[col.property]) || 0), 0)
      sums[idx] = col.property === 'total_mileage' || col.property === 'dispatch_count'
        ? val.toLocaleString()
        : '¥' + val.toFixed(2)
    } else {
      sums[idx] = ''
    }
  })
  return sums
}

function deptSummary({ columns, data }) {
  const sums = []
  columns.forEach((col, idx) => {
    if (idx === 0) { sums[idx] = '合计'; return }
    const baseFields = ['dispatch_count', 'total_mileage', 'fuel_cost', 'toll_cost', 'parking_cost', 'total_cost']
    const extraFields = includeVehicleLevelCost.value
      ? ['maintenance_cost', 'repair_expense', 'insurance_expense', 'other_expense']
      : []
    const fields = [...baseFields, ...extraFields]
    if (fields.includes(col.property)) {
      const val = data.reduce((prev, curr) => prev + (Number(curr[col.property]) || 0), 0)
      sums[idx] = col.property === 'total_mileage' || col.property === 'dispatch_count'
        ? val.toLocaleString()
        : '¥' + val.toFixed(2)
    } else {
      sums[idx] = ''
    }
  })
  return sums
}

function renderCharts() {
  const vs = reportData.value.vehicle_stats || []
  if (!vs.length) return

  if (pieChart) pieChart.dispose()
  if (barChart) barChart.dispose()

  pieChart = echarts.init(pieChartRef.value)
  const s = reportData.value.summary || {}

  const pieData = [
    { value: s.total_fuel_cost || 0, name: '油费', itemStyle: { color: '#409eff' } },
    { value: vs.reduce((a, v) => a + (v.toll_cost || 0), 0), name: '过路费', itemStyle: { color: '#67c23a' } },
    { value: vs.reduce((a, v) => a + (v.parking_cost || 0), 0), name: '停车费', itemStyle: { color: '#909399' } },
  ]
  if (includeVehicleLevelCost.value) {
    pieData.push({ value: s.total_maintenance_cost || 0, name: '维保', itemStyle: { color: '#e6a23c' } })
    pieData.push({ value: vs.reduce((a, v) => a + (v.repair_expense || 0), 0), name: '维修费', itemStyle: { color: '#f56c6c' } })
    pieData.push({ value: vs.reduce((a, v) => a + (v.insurance_expense || 0), 0), name: '保险费', itemStyle: { color: '#b37feb' } })
  }

  pieChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: ¥{c} ({d}%)' },
    legend: { bottom: 0 },
    series: [{ type: 'pie', radius: ['40%', '70%'], label: { formatter: '{b}\n¥{c}' }, data: pieData }],
  })

  barChart = echarts.init(barChartRef.value)
  const barSeries = [
    { name: '油费', type: 'bar', stack: 'cost', data: vs.map(v => v.fuel_cost), itemStyle: { color: '#409eff' } },
    { name: '过路费', type: 'bar', stack: 'cost', data: vs.map(v => v.toll_cost), itemStyle: { color: '#67c23a' } },
    { name: '停车费', type: 'bar', stack: 'cost', data: vs.map(v => v.parking_cost), itemStyle: { color: '#909399' } },
  ]
  if (includeVehicleLevelCost.value) {
    barSeries.push({ name: '维保', type: 'bar', stack: 'cost', data: vs.map(v => v.maintenance_cost), itemStyle: { color: '#e6a23c' } })
    barSeries.push({ name: '维修', type: 'bar', stack: 'cost', data: vs.map(v => v.repair_expense), itemStyle: { color: '#f56c6c' } })
    barSeries.push({ name: '保险', type: 'bar', stack: 'cost', data: vs.map(v => v.insurance_expense), itemStyle: { color: '#b37feb' } })
  }
  const legendData = barSeries.map(s => s.name)

  barChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: legendData, bottom: 0 },
    grid: { left: 60, right: 20, top: 20, bottom: 50 },
    xAxis: { type: 'category', data: vs.map(v => v.plate_no) },
    yAxis: { type: 'value', name: '元' },
    series: barSeries,
  })
}

watch(activeTab, async (val) => {
  if (val === 'chart') {
    await nextTick()
    renderCharts()
  }
})

watch(includeVehicleLevelCost, async () => {
  if (activeTab.value === 'chart') {
    await nextTick()
    renderCharts()
  }
})

onMounted(loadReport)
</script>

<style scoped>
.report-page { }
.filter-card { margin-bottom: 16px; }
.filter-form { display: flex; flex-wrap: wrap; gap: 0; align-items: center; margin-bottom: 8px; }
.summary-row { margin-bottom: 16px; }
.stat-card { text-align: center; }
.stat-value { font-size: 20px; font-weight: 700; }
.stat-label { font-size: 12px; color: #666; margin-top: 4px; }
.report-tabs { background: #fff; padding: 12px; border-radius: 4px; }
.cost-total { font-weight: 600; color: #f56c6c; }
</style>
