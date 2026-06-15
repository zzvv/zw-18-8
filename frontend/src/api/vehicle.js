import request from './request.js'

export function listVehicles(params) {
  return request.get('/vehicles', { params })
}

export function createVehicle(data) {
  return request.post('/vehicles', data)
}

export function updateVehicle(id, data) {
  return request.put(`/vehicles/${id}`, data)
}

export function deleteVehicle(id) {
  return request.delete(`/vehicles/${id}`)
}
