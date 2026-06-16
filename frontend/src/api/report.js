import request from './request.js'

export function getVehicleOperationsReport(params) {
  return request.get('/report/vehicle-operations', { params })
}

export function getExportUrl(params) {
  const query = new URLSearchParams()
  if (params.start_date) query.append('start_date', params.start_date)
  if (params.end_date) query.append('end_date', params.end_date)
  if (params.vehicle_id) query.append('vehicle_id', params.vehicle_id)
  if (params.driver_id) query.append('driver_id', params.driver_id)
  if (params.department) query.append('department', params.department)
  const token = localStorage.getItem('token')
  return `/api/report/vehicle-operations/export?${query.toString()}&token=${token}`
}
