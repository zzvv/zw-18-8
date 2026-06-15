<template>
  <div class="dashboard">
    <el-row :gutter="16">
      <el-col :span="6" v-for="item in statCards" :key="item.label">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value" :style="{ color: item.color }">{{ item.value }}</div>
          <div class="stat-label">{{ item.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-16">
      <el-col :span="12">
        <el-card title="近7日里程趋势">
          <div ref="mileageChart" style="height: 280px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card title="近6个月费用趋势">
          <div ref="expenseChart" style="height: 280px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-16">
      <el-col :span="12">
        <el-card>
          <template #header>近期维保提醒</template>
          <el-table :data="upcomingMaintenance" size="small">
            <el-table-column prop="vehicle.plate_no" label="车牌" width="120" />
            <el-table-column prop="maintenance_type" label="类型" />
            <el-table-column prop="scheduled_date" label="计划日期" width="120">
              <template #default="{ row }">{{ fmtDate(row.scheduled_date) }}</template>
            </el-table-column>
            <el-table-column prop="days_until" label="剩余天数" width="90">
              <template #default="{ row }">
                <el-tag v-if="row.days_until <= 3" type="danger" size="small">{{ row.days_until }}天</el-tag>
                <el-tag v-else-if="row.days_until <= 7" type="warning" size="small">{{ row.days_until }}天</el-tag>
                <span v-else>{{ row.days_until }}天</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>最近调度单</template>
          <el-table :data="recentDispatches" size="small">
            <el-table-column prop="order_no" label="单号" width="160" />
            <el-table-column prop="destination" label="目的地" />
            <el-table-column prop="status" label="状态" width="90">
              <template #default="{ row }">
                <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间" width="160">
              <template #default="{ row }">{{ fmtDateTime(row.created_at) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getDashboard } from '../api/dashboard.js'

const statCards = ref([])
const upcomingMaintenance = ref([])
const recentDispatches = ref([])
const mileageChart = ref(null)
const expenseChart = ref(null)

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

function fmtDateTime(d) {
  if (!d) return '-'
  return d.replace('T', ' ').substring(0, 16)
}

function statusText(s) {
  const map = { pending: '待派车', assigned: '已派车', in_progress: '进行中', completed: '已完成' }
  return map[s] || s
}

function statusType(s) {
  const map = { pending: 'info', assigned: 'warning', in_progress: 'primary', completed: 'success' }
  return map[s] || 'info'
}

onMounted(async () => {
  const data = await getDashboard()
  const s = data.stats
  statCards.value = [
    { label: '车辆总数', value: s.total_vehicles, color: '#409eff' },
    { label: '可用车辆', value: s.available_vehicles, color: '#67c23a' },
    { label: '出车中', value: s.on_duty_vehicles, color: '#e6a23c' },
    { label: '维修中', value: s.in_repair_vehicles, color: '#f56c6c' },
    { label: '司机总数', value: s.total_drivers, color: '#409eff' },
    { label: '待派车', value: s.pending_dispatches, color: '#909399' },
    { label: '今日完成', value: s.completed_dispatches_today, color: '#67c23a' },
    { label: '本月费用', value: '¥' + (s.total_expenses_this_month || 0).toFixed(2), color: '#f56c6c' },
  ]
  upcomingMaintenance.value = data.upcoming_maintenance || []
  recentDispatches.value = data.recent_dispatches || []

  await nextTick()

  const mc = echarts.init(mileageChart.value)
  mc.setOption({
    tooltip: {},
    xAxis: { type: 'category', data: data.mileage_trend.map(i => i.date) },
    yAxis: { type: 'value', name: '公里' },
    series: [{ data: data.mileage_trend.map(i => i.mileage), type: 'bar', itemStyle: { color: '#409eff' } }]
  })

  const ec = echarts.init(expenseChart.value)
  ec.setOption({
    tooltip: {},
    xAxis: { type: 'category', data: data.expense_trend.map(i => i.month) },
    yAxis: { type: 'value', name: '元' },
    series: [{ data: data.expense_trend.map(i => i.amount), type: 'line', smooth: true, areaStyle: { color: 'rgba(103,194,58,0.2)' }, itemStyle: { color: '#67c23a' } }]
  })
})
</script>

<style scoped>
.stat-card { text-align: center; }
.stat-value { font-size: 24px; font-weight: 700; }
.stat-label { font-size: 13px; color: #666; margin-top: 6px; }
.mt-16 { margin-top: 16px; }
</style>
