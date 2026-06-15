import request from './request.js'

export function listMaintenance(params) {
  return request.get('/maintenance', { params })
}

export function createMaintenance(data) {
  return request.post('/maintenance', data)
}

export function completeMaintenance(id) {
  return request.post(`/maintenance/${id}/complete`)
}
